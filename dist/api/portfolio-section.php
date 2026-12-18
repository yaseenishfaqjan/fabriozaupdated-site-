<?php
/**
 * Returns the REST of one gallery section as ready-made tile HTML.
 *
 * Gated on the SESSION, not on a signature. This endpoint MINTS signed media
 * URLs, so an unauthenticated caller reaching it would be handed working links
 * to every photo in a section - the one thing the whole gate exists to stop.
 * portfolio-media.php can be session-free precisely because it only CHECKS a
 * signature; this one issues them.
 *
 * It answers with HTML rather than JSON items on purpose: pf_tile_html() is
 * the single implementation of a tile, shared with the page. A second copy
 * written in JavaScript would drift the first time a tile gained an attribute.
 */
require_once __DIR__ . '/portfolio_lib.php';

header('Content-Type: application/json');
header('X-Robots-Tag: noindex, nofollow');
header('Cache-Control: no-store, private');
header('X-Content-Type-Options: nosniff');

/* Opened BEFORE the gate check, not after. $db was assigned below it,
   so pf_visitor_id($db) received an undefined variable - and ?PDO
   accepts null, so PHP raised nothing and the function silently fell
   back to its session-only path. The revocation check would have been
   present in the source and dead at runtime. */
$db = crm_db();
$vid = pf_visitor_id($db);
if (!$vid) { http_response_code(401); echo '{"ok":false}'; exit; }

$slug   = (string)($_GET['cat'] ?? '');
$offset = max(0, (int)($_GET['from'] ?? 0));

$sec = pf_section($db, $slug, $offset);
if ($sec === null) { http_response_code(404); echo '{"ok":false}'; exit; }

$html = '';
foreach ($sec['items'] as $it) { $html .= pf_tile_html($it, $sec['title'], $sec['slug']); }

pf_log($db, $vid, 'section_expand', $sec['slug']);

echo json_encode([
    'ok'    => true,
    'count' => count($sec['items']),
    'total' => $sec['total'],
    'html'  => $html,
], JSON_UNESCAPED_SLASHES);
