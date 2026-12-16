<?php
/**
 * Streams one private portfolio file, gated by an HMAC-signed URL.
 *
 * DELIBERATELY DOES NOT CALL session_start().
 *
 * That is the whole performance argument for signed URLs over a session
 * check. PHP serialises access to a session file: with session_start() here,
 * a 24-image grid would queue 24 requests behind one lock and the gallery
 * would crawl on a phone. The signature carries the authorisation instead,
 * and it expires, so a copied link stops working within PF_URL_TTL.
 *
 * The signature covers path AND expiry, so neither can be edited. Hidden
 * files are refused by pf_media_path() even with a currently-valid URL,
 * which is what makes the admin's hide toggle immediate rather than
 * "immediate once every outstanding link expires".
 */

require_once __DIR__ . '/portfolio_lib.php';

header('X-Robots-Tag: noindex, nofollow, noimageindex');
header('X-Content-Type-Options: nosniff');
header('Referrer-Policy: no-referrer');

$rel = (string)($_GET['p'] ?? '');
$exp = (string)($_GET['e'] ?? '');
$sig = (string)($_GET['s'] ?? '');

function pf_deny(int $code = 403): void {
    http_response_code($code);
    header('Cache-Control: no-store');
    header('Content-Type: text/plain; charset=utf-8');
    // One message for every failure mode. A different message for "expired"
    // vs "bad signature" vs "hidden" tells a prober which knob to turn.
    exit('Not available.');
}

if ($rel === '' || $exp === '' || $sig === '') { pf_deny(400); }

$db = crm_db();
if (!pf_media_verify($db, $rel, $exp, $sig)) { pf_deny(); }

$file = pf_media_path($db, $rel);
if ($file === null) { pf_deny(404); }

$ext = strtolower(pathinfo($file, PATHINFO_EXTENSION));
$types = [
    'webp' => 'image/webp', 'avif' => 'image/avif', 'jpg' => 'image/jpeg',
    'jpeg' => 'image/jpeg', 'png' => 'image/png', 'mp4' => 'video/mp4',
];
if (!isset($types[$ext])) { pf_deny(415); }

$size = filesize($file);
$mtime = filemtime($file);
$etag = '"' . md5($rel . '|' . $mtime . '|' . $size) . '"';

header('Content-Type: ' . $types[$ext]);
header('ETag: ' . $etag);
header('Last-Modified: ' . gmdate('D, d M Y H:i:s', $mtime) . ' GMT');
header('Accept-Ranges: bytes');
// PRIVATE, never public: these are a client's portfolio images and must not
// be stored by Cloudflare or any shared proxy. The browser may keep them for
// as long as the signature is valid, which covers the visit.
$remaining = max(0, (int)$exp - time());
header('Cache-Control: private, max-age=' . $remaining . ', no-transform');

if (($_SERVER['HTTP_IF_NONE_MATCH'] ?? '') === $etag) {
    http_response_code(304);
    exit;
}

/* ---- Range support ----------------------------------------------------
   Without this a <video> cannot seek: the browser asks for a byte range,
   gets the whole file with a 200, and the scrub bar does nothing. Images
   never use it, so the cost is only on video. */
$start = 0; $end = $size - 1;
$range = $_SERVER['HTTP_RANGE'] ?? '';
if ($range !== '' && preg_match('/^bytes=(\d*)-(\d*)$/', $range, $m)) {
    if ($m[1] === '' && $m[2] === '') { /* bytes=- is malformed; ignore */ }
    elseif ($m[1] === '') {                       // bytes=-N  (last N bytes)
        $start = max(0, $size - (int)$m[2]);
    } else {
        $start = (int)$m[1];
        if ($m[2] !== '') { $end = min((int)$m[2], $size - 1); }
    }
    if ($start > $end || $start >= $size) {
        http_response_code(416);
        header('Content-Range: bytes */' . $size);
        exit;
    }
    http_response_code(206);
    header('Content-Range: bytes ' . $start . '-' . $end . '/' . $size);
}

header('Content-Length: ' . ($end - $start + 1));
if (ob_get_level()) { ob_end_clean(); }

$fh = fopen($file, 'rb');
if ($fh === false) { pf_deny(500); }
fseek($fh, $start);
$left = $end - $start + 1;
while ($left > 0 && !feof($fh)) {
    $chunk = fread($fh, min(262144, $left));
    if ($chunk === false) { break; }
    echo $chunk;
    $left -= strlen($chunk);
    flush();
}
fclose($fh);
