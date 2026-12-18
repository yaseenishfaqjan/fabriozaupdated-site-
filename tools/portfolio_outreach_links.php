<?php
/**
 * Create one personal portfolio link per lead, for outreach.
 *
 * Why this exists: /admin/portfolio.php creates links ONE AT A TIME, which is
 * fine for a single buyer and useless for a follow-up push over 80 leads.
 *
 * DRY RUN unless --write is passed. Nothing is created without it.
 *
 * It is NOT served by the web server: this file lives in tools/, the Dockerfile
 * copies only dist/, so it has to be docker cp'd in to run. That is deliberate
 * - it mints access tokens, and a web-reachable copy would be an open door.
 *
 * It does NOT send email. It writes a CSV you work from, one message at a time,
 * because 250 cold emails in an hour from a shared mailbox is how a sending
 * address gets throttled - and the address that stops working is the one your
 * real quotes go out from.
 *
 *   php portfolio_outreach_links.php [--limit=40] [--min-qty=50] [--days=180]
 *                                    [--status=new] [--expires=YYYY-MM-DD]
 *                                    [--out=/var/data/exports/outreach.csv]
 *                                    [--write]
 */

require '/var/www/html/api/portfolio_lib.php';

$opt = getopt('', ['limit::','min-qty::','days::','status::','expires::','out::','write','include-own','include-inbox']);
$LIMIT   = isset($opt['limit'])     ? max(1, (int)$opt['limit'])   : 40;
$MINQTY  = isset($opt['min-qty'])   ? max(0, (int)$opt['min-qty']) : 50;
$DAYS    = isset($opt['days'])      ? max(1, (int)$opt['days'])    : 180;
$STATUS  = $opt['status']   ?? 'new';
$EXPIRES = $opt['expires']  ?? null;
$OUT     = $opt['out']      ?? '/var/data/exports/portfolio_outreach.csv';
$WRITE   = isset($opt['write']);

if ($EXPIRES !== null && !preg_match('/^\d{4}-\d{2}-\d{2}$/', $EXPIRES)) {
    fwrite(STDERR, "--expires must be YYYY-MM-DD\n"); exit(1);
}

/* Quantity is free text: "500-1000", "100 - 250", "50+", "approx 200".
   Take the LARGEST number in the string - a range's top is what the buyer is
   willing to go to, and it is the figure worth sorting on. Returns 0 when the
   field says nothing numeric, which excludes the lead rather than guessing. */
function qty_ceiling(?string $raw): int {
    if ($raw === null || trim($raw) === '') return 0;
    if (!preg_match_all('/\d[\d,]*/', $raw, $m)) return 0;
    $max = 0;
    foreach ($m[0] as $n) { $v = (int)str_replace(',', '', $n); if ($v > $max) $max = $v; }
    return $max;
}

/* TWO KINDS OF ROW IN THIS TABLE ARE NOT BUYERS, and both would be emailed
   by a naive "contact every lead" pass.

   1. The owner's own test submissions. #30 "Storehouse360" is the largest
      stated quantity in the whole table (500-1000) and is the owner's other
      project, not a customer. Sorting by quantity puts it first, which is
      exactly how a test row becomes "our most valuable lead".

   2. form_type 'Inbox Email' - 133 of the 153 recent rows. These are messages
      pulled in from the mailbox, not people who filled in a form: 0 of 133
      stated a quantity and 0 gave consent. Mailing them is mailing strangers
      who never enquired, which is how a sending address gets complained about
      and then throttled - and the address that stops working is the one real
      quotes go out from. */
$OWN_DOMAINS = ['fabrioza.com','storehouse360.com','scalaro.io','nodevant.com',
                'highletic.co.uk','apolloixofficial.com','example.com','test.com'];
$OWN_WORDS   = ['storehouse','scalaro','nodevant','fabrioza','ishfaq','yaseen','yasin','highletic'];
$INC_OWN     = isset($opt['include-own']);
$INC_INBOX   = isset($opt['include-inbox']);

function is_own(array $r, array $domains, array $words): bool {
    $at = strrchr($r['email'] ?? '', '@');
    if ($at !== false && in_array(strtolower(substr($at, 1)), $domains, true)) return true;
    $hay = strtolower(($r['company'] ?? '') . ' ' . ($r['name'] ?? '') . ' ' . ($r['email'] ?? ''));
    foreach ($words as $w) if (strpos($hay, $w) !== false) return true;
    return false;
}

$db = crm_db();
pf_migrate($db);

$sql = "SELECT id, created_at, name, email, company, country, product_type,
               quantity, lead_score, status, form_type
        FROM leads
        WHERE email LIKE '%@%'
          AND julianday('now') - julianday(created_at) <= :days";
$params = [':days' => $DAYS];
if ($STATUS !== 'any') {
    $sql .= " AND COALESCE(status,'') IN ('', :st)";
    $params[':st'] = $STATUS;
}
$sql .= " ORDER BY created_at DESC";
$st = $db->prepare($sql);
$st->execute($params);
$rows = $st->fetchAll(PDO::FETCH_ASSOC);

/* One address can appear on several leads. Keep the biggest-quantity row per
   address: two links to the same person reads as a mail-merge gone wrong. */
$byEmail = [];
$skipOwn = 0; $skipInbox = 0;
foreach ($rows as $r) {
    if (!$INC_OWN && is_own($r, $OWN_DOMAINS, $OWN_WORDS)) { $skipOwn++; continue; }
    if (!$INC_INBOX && strcasecmp(trim($r['form_type'] ?? ''), 'Inbox Email') === 0) { $skipInbox++; continue; }
    $r['_qty'] = qty_ceiling($r['quantity']);
    if ($r['_qty'] < $MINQTY) continue;
    $k = strtolower(trim($r['email']));
    if (!isset($byEmail[$k]) || $r['_qty'] > $byEmail[$k]['_qty']) $byEmail[$k] = $r;
}
$cand = array_values($byEmail);
usort($cand, fn($a, $b) => [$b['_qty'], $b['created_at']] <=> [$a['_qty'], $a['created_at']]);
$cand = array_slice($cand, 0, $LIMIT);

printf("  source      : %d leads with an email in the last %d days, status '%s'\n", count($rows), $DAYS, $STATUS);
printf("  excluded    : %d owner/test rows, %d 'Inbox Email' rows (never filled a form)\n", $skipOwn, $skipInbox);
printf("  qualifying  : %d distinct addresses at %d pieces or more\n", count($byEmail), $MINQTY);
printf("  taking      : %d\n", count($cand));
printf("  mode        : %s\n\n", $WRITE ? 'WRITE - links will be created' : 'DRY RUN - nothing created');

if (!$cand) { echo "  nothing to do\n"; exit(0); }

$dir = dirname($OUT);
if ($WRITE && !is_dir($dir)) mkdir($dir, 0750, true);

$fh = null;
if ($WRITE) {
    $fh = fopen($OUT, 'w');
    if (!$fh) { fwrite(STDERR, "cannot write $OUT\n"); exit(1); }
    fputcsv($fh, ['lead_id','created','name','company','email','country',
                  'product','quantity','link']);
}

$made = 0;
foreach ($cand as $r) {
    /* The label is what you will see in the admin beside the link, and it is
       the only way to tell whose link you are revoking later. */
    $label = trim(($r['company'] ?: $r['name'] ?: 'lead') . ' - #' . $r['id']);
    $link  = '(dry run - no link created)';
    if ($WRITE) {
        $tok  = pf_token_create($db, $label, $EXPIRES);
        $link = 'https://fabrioza.com/portfolio?key=' . $tok;
        fputcsv($fh, [$r['id'], substr($r['created_at'],0,10), $r['name'], $r['company'],
                      $r['email'], $r['country'], $r['product_type'], $r['quantity'], $link]);
        $made++;
    }
    printf("    #%-5s %-7s %-28s %s\n", $r['id'], $r['_qty'],
           substr($r['company'] ?: $r['name'] ?: '-', 0, 28), substr($r['created_at'],0,10));
}
if ($fh) fclose($fh);

if ($WRITE) {
    chmod($OUT, 0640);
    printf("\n  created %d links\n  csv: %s (%d bytes, mode 0640)\n", $made, $OUT, filesize($OUT));
    echo "  revoke any of them in /admin/portfolio.php - the label carries the lead id\n";
} else {
    echo "\n  re-run with --write to create the links and the csv\n";
}
