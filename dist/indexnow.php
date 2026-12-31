<?php
/**
 * IndexNow submitter for fabrioza.com
 *
 * Reads sitemap.xml from disk (never over HTTPS: a self-referencing request
 * from inside the container goes back out through Cloudflare and can be
 * served a STALE sitemap, which would submit the wrong URL list) and pushes
 * every <loc> to IndexNow, feeding Bing + Yandex in one call.
 *
 * ---------------------------------------------------------------------
 * THIS ENDPOINT IS GUARDED. It used to be open, and that was a real hole:
 * it submits all ~171 sitemap URLs on EVERY request, with no auth and no
 * rate limit, so anybody - or any crawler that merely FETCHED the path -
 * fired a full submission. Repeat hits earn a 429 from IndexNow and can get
 * the key throttled, and the key itself cannot be the secret because it is
 * published at /<key>.txt by design (that publication is how IndexNow
 * verifies ownership). Measured 31 Dec 2026: a single reachability check
 * triggered a live submission of all 171 URLs.
 *
 * Two ways in, and NEITHER puts a secret in the repo:
 *
 *   1. CLI - no token needed, because reaching it already requires server
 *      access, which outranks any token we could check:
 *        docker exec fabrioza-web php /var/www/html/indexnow.php
 *      This is the form to put in cron.
 *
 *   2. HTTP - send the token as a HEADER:
 *        curl -s -H "X-IndexNow-Token: <token>" https://fabrioza.com/indexnow.php
 *      A header is used rather than ?token= because query strings are
 *      written to access logs, Cloudflare analytics and Referer headers.
 *      ?token= is still accepted for a browser, but it leaks that way -
 *      prefer the header.
 *
 * The token lives in INDEXNOW_TOKEN, set in /opt/fabrioza/.env (gitignored)
 * AND listed in docker-compose.yml's environment: block. BOTH are required -
 * compose reads .env only for substitution, so a variable absent from that
 * block never reaches PHP. That exact trap already cost this project a day
 * with RESEND_API_KEY; the compose file documents it.
 *
 * It FAILS CLOSED: with INDEXNOW_TOKEN unset, HTTP is refused outright
 * rather than falling back to open. An unguarded submitter is the bug being
 * fixed here, so "not configured" must not mean "allow everyone". CLI still
 * works in that state, so the function is never actually lost.
 */

$host = "fabrioza.com";
$sitemapPath = __DIR__ . "/sitemap.xml";
$indexNowKey = "6e0726a1783a50994f70e2ffd2987f22";
$keyLocation = "https://{$host}/{$indexNowKey}.txt";
$endpoint = "https://api.indexnow.org/indexnow";

$isCli = (PHP_SAPI === "cli");

if (!$isCli) {
    header("Content-Type: text/plain");
    // Never let a 403 or a success page be cached and replayed.
    header("Cache-Control: no-store, max-age=0");
    header("X-Robots-Tag: noindex, nofollow");

    $expected = (string) getenv("INDEXNOW_TOKEN");
    if ($expected === "") {
        http_response_code(503);
        die("IndexNow submitter is not configured. Run it on the server instead:\n"
          . "  docker exec fabrioza-web php /var/www/html/indexnow.php\n");
    }

    $supplied = "";
    if (isset($_SERVER["HTTP_X_INDEXNOW_TOKEN"])) {
        $supplied = (string) $_SERVER["HTTP_X_INDEXNOW_TOKEN"];
    } elseif (isset($_GET["token"])) {
        $supplied = (string) $_GET["token"];
    }

    // hash_equals, not ===, so a wrong token cannot be recovered one
    // character at a time from response timing.
    if ($supplied === "" || !hash_equals($expected, $supplied)) {
        http_response_code(403);
        // Deliberately says nothing about which part was wrong, and nothing
        // about whether a token was supplied at all.
        die("Forbidden.\n");
    }
}

$xml = @file_get_contents($sitemapPath);
if ($xml === false) {
    die("ERROR: Could not read sitemap at {$sitemapPath}.\n");
}

$urls = [];
if (preg_match_all('/<loc>(.*?)<\/loc>/', $xml, $matches)) {
    $urls = array_map('trim', $matches[1]);
}
if (empty($urls)) {
    die("ERROR: No <loc> URLs found in sitemap.\n");
}

echo "Found " . count($urls) . " URLs in sitemap.\n";

$payload = json_encode([
    "host" => $host,
    "key" => $indexNowKey,
    "keyLocation" => $keyLocation,
    "urlList" => $urls,
]);

$ch = curl_init($endpoint);
curl_setopt($ch, CURLOPT_POST, true);
curl_setopt($ch, CURLOPT_POSTFIELDS, $payload);
curl_setopt($ch, CURLOPT_HTTPHEADER, ["Content-Type: application/json; charset=utf-8"]);
curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
$response = curl_exec($ch);
$statusCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
curl_close($ch);

echo "Submitted to IndexNow. HTTP status: {$statusCode}\n";
switch ($statusCode) {
    case 200: case 202: echo "SUCCESS: URLs accepted.\n"; break;
    case 400: echo "ERROR 400: Bad request.\n"; break;
    case 403: echo "ERROR 403: Key file not found/matching at {$keyLocation}\n"; break;
    case 422: echo "ERROR 422: URL/key mismatch.\n"; break;
    case 429: echo "ERROR 429: Rate limited.\n"; break;
    default: echo "Unexpected response: {$response}\n";
}
