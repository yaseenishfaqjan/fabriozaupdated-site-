<?php
/**
 * Collector for client-side JavaScript errors.
 *
 * WHY IT EXISTS. The site had no error tracking of any kind, so the only way
 * anyone learned that something was broken in a visitor's browser was if the
 * visitor said so - and they do not. On 3 Dec 2026 a console message seen in
 * a preview browser was reported as a site-wide bug and turned out to come
 * from the browser, not the site. There was no way to tell the difference
 * from here. This is that way.
 *
 * ONE ROW PER DISTINCT FAULT. The table is keyed on a fingerprint of the
 * message, script and line, so a script broken on a busy page increments a
 * counter instead of writing a row per pageview.
 *
 * WHAT IT DELIBERATELY DOES NOT DO:
 *  - no raw IP (ip_hash only, as everywhere else here)
 *  - no cookies, no session, no identifiers of any kind
 *  - no CSRF token, because an error report must still get through when the
 *    page is too broken to have fetched one; the abuse surface is handled by
 *    hard size caps and a per-IP rate limit instead
 *  - never echoes any part of the request back
 */
declare(strict_types=1);

require __DIR__ . '/db.php';

header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
    http_response_code(405);
    echo '{"ok":false}';
    exit;
}

/* A report is small. Anything large is not one, and reading it would be the
   bug. 8 KB is roughly four times the longest real stack seen in testing. */
$raw = file_get_contents('php://input', false, null, 0, 8192);
$data = json_decode((string)$raw, true);
if (!is_array($data)) {
    http_response_code(400);
    echo '{"ok":false}';
    exit;
}

function ce_str($v, int $max): string
{
    if (!is_scalar($v)) { return ''; }
    $s = preg_replace('/[\x00-\x08\x0B\x0C\x0E-\x1F]/', '', (string)$v);
    $s = trim((string)$s);
    return mb_substr($s, 0, $max);
}

$message = ce_str($data['message'] ?? '', 500);
if ($message === '') {
    http_response_code(400);
    echo '{"ok":false}';
    exit;
}

$kind   = ce_str($data['kind'] ?? 'error', 24);
$source = ce_str($data['source'] ?? '', 300);
$stack  = ce_str($data['stack'] ?? '', 4000);
$page   = ce_str($data['page'] ?? '', 300);
$line   = (int)($data['line'] ?? 0);
$col    = (int)($data['col'] ?? 0);
$ua     = ce_str($_SERVER['HTTP_USER_AGENT'] ?? '', 300);

/* The fingerprint is what makes this one row per FAULT. The page is left out
   on purpose: one broken shared script is one bug, not 156 of them, and
   `page` keeps whichever page reported it first so there is still somewhere
   to go and reproduce it. */
$fingerprint = hash('sha256', $message . '|' . $source . '|' . $line . '|' . $col);

try {
    $db = crm_db();

    /* Rate limit per IP. A page that throws in a loop, or someone poking the
       endpoint, must not be able to fill the table. Deliberately generous
       enough that a genuinely broken page still reports its first faults.
       Shares the rate_limits table, under its own key space so it cannot
       exhaust a visitor's form-submission allowance. */
    if (!crm_rate_limit_ok($db, 'cerr:' . crm_ip_hash(), 30, 3600)) {
        http_response_code(429);
        echo '{"ok":false}';
        exit;
    }

    // UPSERT: first sighting inserts, every later one bumps the counter.
    $st = $db->prepare(
        'INSERT INTO client_errors
           (fingerprint, kind, message, source, line, col, stack, page,
            user_agent, ip_hash)
         VALUES (?,?,?,?,?,?,?,?,?,?)
         ON CONFLICT(fingerprint) DO UPDATE SET
           seen      = seen + 1,
           last_seen = CURRENT_TIMESTAMP,
           resolved  = 0'
    );
    $args = [$fingerprint, $kind, $message, $source, $line, $col,
             $stack, $page, $ua, crm_ip_hash()];

    /* Retry a busy database, briefly. PRAGMA busy_timeout already covers the
       ordinary case of waiting for another writer, and closing the rate
       limiter's cursor removed the snapshot-upgrade failure that was losing
       13 writes in 25. One lock still got through under a real page burst -
       several beacons plus the popup counter landing in the same instant -
       and an error report is exactly the thing that must not be dropped when
       the page is busy failing.

       Five tries, 250ms worst case. Three at 60ms was not enough on a COLD
       database: the first request to a fresh volume runs the whole migration
       chain, which is a long write, and beacons arriving during it lost 2 of
       3. Nothing here is latency-sensitive - the browser has already sent
       and forgotten. */
    for ($try = 1; ; $try++) {
        try {
            $st->execute($args);
            break;
        } catch (PDOException $e) {
            if ($try >= 5 || stripos($e->getMessage(), 'locked') === false) {
                throw $e;
            }
            usleep(25000 * $try);
        }
    }
} catch (Throwable $e) {
    // Never let the error reporter become the error. Log and answer 200:
    // the browser can do nothing useful with a failure here.
    error_log('client-error collector: ' . $e->getMessage());
}

echo '{"ok":true}';
