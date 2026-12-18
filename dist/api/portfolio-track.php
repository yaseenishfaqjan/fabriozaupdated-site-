<?php
/**
 * Records one portfolio interaction against the signed-in visitor.
 * Called by sendBeacon, so it must answer fast and never block the page.
 * The visitor id comes from the SESSION, never from the request body - a
 * posted id would let anyone write activity onto someone else's lead.
 */
require_once __DIR__ . '/portfolio_lib.php';

header('Content-Type: application/json');
header('X-Robots-Tag: noindex, nofollow');
header('Cache-Control: no-store');

/* Opened BEFORE the gate check, not after. $db was assigned below it,
   so pf_visitor_id($db) received an undefined variable - and ?PDO
   accepts null, so PHP raised nothing and the function silently fell
   back to its session-only path. The revocation check would have been
   present in the source and dead at runtime. */
$db = crm_db();
$vid = pf_visitor_id($db);
if (!$vid) { http_response_code(204); exit; }

$raw = file_get_contents('php://input') ?: '';
$in  = json_decode($raw, true);
if (!is_array($in)) { http_response_code(400); echo '{"ok":false}'; exit; }

$allowed = ['category_view','media_open','pdf_download','whatsapp_click','quote_click','section_expand'];
$event   = (string)($in['event'] ?? '');
if (!in_array($event, $allowed, true)) { http_response_code(400); echo '{"ok":false}'; exit; }

$detail = substr(preg_replace('/[^\w \-\/\.]/u', '', (string)($in['detail'] ?? '')), 0, 120);

pf_log($db, $vid, $event, $detail);
echo '{"ok":true}';
