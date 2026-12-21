<?php
/**
 * One-click unsubscribe.
 *
 * TWO DOORS, AND THE DIFFERENCE IS DELIBERATE:
 *
 *   POST  - RFC 8058 one-click. Gmail and Outlook show their own
 *           "Unsubscribe" button beside the sender and POST to this URL when
 *           it is pressed. That is a real human action, so it opts the person
 *           out immediately and answers 200 with no page.
 *
 *   GET   - the link in the email body. This does NOT opt anybody out on its
 *           own: it shows a page with one button that POSTs. Gmail, Outlook
 *           and most corporate security gateways PREFETCH every link in a
 *           message to scan it. A GET that unsubscribed would fire from a
 *           scanner, silently removing warm leads who never touched it, and
 *           nobody would ever know why the list shrank.
 *
 * So the one-click experience exists where the standard defines it, and the
 * body link is immune to prefetch. Both end in the same place.
 */

require_once __DIR__ . '/../api/outreach_lib.php';

$db = crm_db();
ob_migrate($db);

$token = (string)($_GET['t'] ?? $_POST['t'] ?? '');
$isPost = ($_SERVER['REQUEST_METHOD'] ?? 'GET') === 'POST';

// RFC 8058: the one-click body is List-Unsubscribe=One-Click
$oneClick = $isPost && (
    (($_POST['List-Unsubscribe'] ?? '') === 'One-Click') ||
    (($_POST['confirm'] ?? '') === '1')
);

$done = false; $known = false;
if ($token !== '') {
    $st = $db->prepare('SELECT id FROM leads WHERE unsub_token = ?');
    $st->execute([$token]);
    $known = (bool)$st->fetchColumn();
    if ($oneClick && $known) {
        ob_unsubscribe($db, $token);
        $done = true;
    }
}

// A mail client's one-click POST wants a bare 200, not a web page.
if ($isPost && ($_POST['List-Unsubscribe'] ?? '') === 'One-Click') {
    header('Content-Type: text/plain; charset=utf-8');
    http_response_code($done ? 200 : 400);
    echo $done ? "Unsubscribed.\n" : "Unknown link.\n";
    exit;
}

header('Content-Type: text/html; charset=utf-8');
header('X-Robots-Tag: noindex, nofollow');
?><!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title><?= $done ? 'Unsubscribed' : 'Unsubscribe' ?> — FABRIOZA</title>
<style>
  :root{--ink:#0A0A0A;--paper:#F7F7F5;--line:#D7D7D2;--green:#4A7C59;--dim:#5A5A55}
  *{box-sizing:border-box}
  body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;
       background:var(--paper);color:var(--ink);
       font-family:ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
       padding:max(24px,env(safe-area-inset-top,0px)) max(20px,env(safe-area-inset-left,0px))}
  .c{max-width:440px;width:100%;background:#fff;border:1px solid var(--line);border-radius:14px;padding:30px 26px}
  .b{font-weight:800;letter-spacing:.14em;font-size:12px;color:var(--green);margin:0 0 16px}
  h1{font-size:21px;line-height:1.3;margin:0 0 10px}
  p{font-size:15px;line-height:1.6;color:var(--dim);margin:0 0 14px}
  button{appearance:none;border:0;border-radius:9px;background:var(--green);color:#fff;
         font:inherit;font-weight:650;font-size:15px;padding:13px 20px;min-height:46px;width:100%;cursor:pointer}
  button:hover{filter:brightness(1.07)}
  a{color:var(--green)}
  .q{font-size:13px;color:var(--dim);margin-top:18px;padding-top:16px;border-top:1px solid var(--line)}
</style>
</head><body>
<main class="c">
  <p class="b">FABRIOZA</p>
<?php if ($done): ?>
  <h1>You're unsubscribed</h1>
  <p>We won't email you again. Nothing else is needed from you.</p>
  <p>If you ever want a quote, you can still reach us at
     <a href="mailto:info@fabrioza.com">info@fabrioza.com</a> — we'll only reply, never add you back to a list.</p>
<?php elseif (!$known): ?>
  <h1>That link isn't valid</h1>
  <p>It may have already been used, or been shortened by an email client.
     Email <a href="mailto:info@fabrioza.com">info@fabrioza.com</a> and we'll
     take you off by hand the same day.</p>
<?php else: ?>
  <h1>Stop receiving emails from FABRIOZA?</h1>
  <p>One click and we won't contact you again about your enquiry.</p>
  <form method="post">
    <input type="hidden" name="t" value="<?= htmlspecialchars($token, ENT_QUOTES) ?>">
    <input type="hidden" name="confirm" value="1">
    <button type="submit">Yes, unsubscribe me</button>
  </form>
  <p class="q">Nothing happens until you press the button — your email provider
     may have opened this page by itself to check the link was safe.</p>
<?php endif; ?>
</main>
</body></html>
