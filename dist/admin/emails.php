<?php
/**
 * Every email the site has sent, newest first.
 *
 * There was no single place to see this: lead.php shows one lead's history and
 * nothing showed the whole log, so checking a batch meant opening each lead or
 * leaving the CRM for the Resend dashboard.
 *
 * The delivery column here is OUR record - it says the provider accepted the
 * message, not that a mailbox received it. Resend knows whether it was
 * delivered, bounced or marked spam; that is a different question and the
 * dashboard link at the bottom is deliberate.
 */
require __DIR__ . '/_lib.php';
adm_require_login();
$db = crm_db();

/* ---- filters ------------------------------------------------------------ */
$kind = (string)($_GET['kind'] ?? 'all');     // all | outreach | seq | auto | failed
$q    = trim((string)($_GET['q'] ?? ''));
$page = max(1, (int)($_GET['p'] ?? 1));
$per  = 100;

$where = [];
$args  = [];
if ($kind === 'outreach') { $where[] = "e.subject LIKE '[outreach]%'"; }
elseif ($kind === 'seq')  { $where[] = "e.subject LIKE '[seq:%'"; }
elseif ($kind === 'auto') { $where[] = "e.subject NOT LIKE '[outreach]%' AND e.subject NOT LIKE '[seq:%'"; }
elseif ($kind === 'failed') { $where[] = "e.status <> 'sent'"; }
if ($q !== '') {
    $where[] = '(e.recipient LIKE ? OR e.subject LIKE ? OR l.name LIKE ? OR l.company LIKE ?)';
    array_push($args, "%$q%", "%$q%", "%$q%", "%$q%");
}
$sqlWhere = $where ? ('WHERE ' . implode(' AND ', $where)) : '';

/* Portfolio opens, one row per lead.
 *
 * The obvious join - portfolio_visitors.lead_id = email_log.lead_id - returns
 * ZERO rows and always will. Signing in to the portfolio CREATES A NEW lead
 * row ("Portfolio Access"), so the visit is recorded against that new row, not
 * against the lead we emailed. Measured: 0 of 462 email rows could ever match
 * that way, while the person who opened it really was an existing lead.
 *
 * There is no stored lead -> portfolio-token mapping to join on instead, so
 * this reaches the right lead two ways and takes either:
 *   a) the visitor typed the address we emailed - one real visitor signed in
 *      under a newly created lead while that address belonged to an older lead
 *      carrying two sent emails;
 *   b) they used a personal link whose label ends "#<lead id>" - another real
 *      visitor signed in with a DIFFERENT address, so (a) alone misses them.
 * Neither covers the other, which is why both are here. 21 of 93 tokens
 * predate the "#id" label format and rely on (a).
 *
 * DISTINCT on (lead, visitor) before the SUM: a visitor matched by both paths
 * would otherwise have their visits counted twice. */
$join = "FROM email_log e
         LEFT JOIN leads l ON l.id = e.lead_id
         LEFT JOIN (
             SELECT lead_id, MAX(seen) AS seen, SUM(visits) AS visits
               FROM (SELECT DISTINCT lead_id, v, seen, visits FROM (
                       SELECT l2.id AS lead_id, pv.id AS v, pv.last_seen AS seen, pv.visits AS visits
                         FROM portfolio_visitors pv
                         JOIN leads l2 ON lower(l2.email) = lower(pv.email)
                        WHERE pv.email <> ''
                       UNION ALL
                       SELECT l3.id, pv.id, pv.last_seen, pv.visits
                         FROM portfolio_visitors pv
                         JOIN portfolio_tokens t ON t.id = pv.token_id
                         JOIN leads l3 ON rtrim(t.label) LIKE '%#' || l3.id
                       UNION ALL
                       SELECT pv.lead_id, pv.id, pv.last_seen, pv.visits
                         FROM portfolio_visitors pv WHERE pv.lead_id IS NOT NULL))
              GROUP BY lead_id) pv ON pv.lead_id = e.lead_id";

$cnt = $db->prepare("SELECT COUNT(*) $join $sqlWhere");
$cnt->execute($args);
$total = (int)$cnt->fetchColumn();
$pages = max(1, (int)ceil($total / $per));
$page  = min($page, $pages);

$st = $db->prepare("SELECT e.*, l.name AS lead_name, l.company AS lead_company,
                           l.unsubscribed, l.bounced, pv.seen AS pf_seen, pv.visits AS pf_visits
                    $join $sqlWhere
                    ORDER BY e.sent_at DESC, e.id DESC
                    LIMIT $per OFFSET " . (($page - 1) * $per));
$st->execute($args);
$rows = $st->fetchAll();

/* ---- counts for the tabs and the strip ---------------------------------- */
$tally = $db->query("SELECT
    COUNT(*) AS total,
    SUM(CASE WHEN status = 'sent' THEN 1 ELSE 0 END) AS ok,
    SUM(CASE WHEN status <> 'sent' THEN 1 ELSE 0 END) AS bad,
    SUM(CASE WHEN subject LIKE '[outreach]%' THEN 1 ELSE 0 END) AS outreach,
    SUM(CASE WHEN subject LIKE '[seq:%' THEN 1 ELSE 0 END) AS seq
  FROM email_log")->fetch();
$tally['auto'] = (int)$tally['total'] - (int)$tally['outreach'] - (int)$tally['seq'];
$optouts = (int)$db->query("SELECT COUNT(*) FROM leads WHERE unsubscribed = 1")->fetchColumn();
$bounces = (int)$db->query("SELECT COUNT(*) FROM leads WHERE bounced = 1")->fetchColumn();
$today   = (int)$db->query("SELECT COUNT(*) FROM email_log WHERE date(sent_at) = date('now')")->fetchColumn();

function em_kind(string $subject): array {
    if (str_starts_with($subject, '[outreach]')) return ['Outreach', 'bg-emerald-100 text-emerald-800'];
    if (str_starts_with($subject, '[seq:'))      return ['Sequence', 'bg-sky-100 text-sky-800'];
    return ['Auto-reply', 'bg-stone-200 text-stone-700'];
}
function em_subject(string $subject): string {
    /* The prefix is shown as a tag, so strip it from the text rather than
       printing it twice. */
    $s = preg_replace('/^\[(outreach|seq:[a-z0-9-]+)\]\s*/i', '', $subject);
    return $s === '' ? $subject : $s;
}
$tabs = [
    'all'      => ['All',        (int)$tally['total']],
    'outreach' => ['Outreach',   (int)$tally['outreach']],
    'seq'      => ['Sequences',  (int)$tally['seq']],
    'auto'     => ['Auto-reply', (int)$tally['auto']],
    'failed'   => ['Failed',     (int)$tally['bad']],
];
function em_url(array $over = []): string {
    $p = array_merge(['kind' => $_GET['kind'] ?? 'all', 'q' => $_GET['q'] ?? '', 'p' => $_GET['p'] ?? 1], $over);
    $p = array_filter($p, fn($v) => $v !== '' && $v !== null);
    return '/admin/emails.php?' . http_build_query($p);
}

adm_head('Emails');
?>
<div class="flex flex-wrap items-end justify-between gap-3 mb-4">
  <h1 class="text-2xl font-bold">Emails sent</h1>
  <div class="text-sm text-stone-500"><?= number_format((int)$tally['total']) ?> in the log &middot; <?= $today ?> today</div>
</div>

<div class="grid grid-cols-2 md:grid-cols-5 gap-3 mb-5">
  <?php
  $strip = [
    ['Delivered to provider', (int)$tally['ok'],   'text-emerald-700'],
    ['Failed',               (int)$tally['bad'],  'text-red-600'],
    ['Outreach',             (int)$tally['outreach'], 'text-stone-900'],
    ['Unsubscribed',         $optouts,            $optouts ? 'text-amber-600' : 'text-stone-400'],
    ['Hard bounced',         $bounces,            $bounces ? 'text-red-600' : 'text-stone-400'],
  ];
  foreach ($strip as [$label, $n, $cls]): ?>
    <div class="bg-white rounded-2xl shadow p-4">
      <div class="text-2xl font-bold <?= $cls ?>"><?= number_format($n) ?></div>
      <div class="text-xs text-stone-500 mt-0.5"><?= e($label) ?></div>
    </div>
  <?php endforeach; ?>
</div>

<div class="flex flex-wrap items-center gap-2 mb-4">
  <?php foreach ($tabs as $k => [$label, $n]):
      $on = $kind === $k; ?>
    <a href="<?= e(em_url(['kind' => $k, 'p' => 1])) ?>"
       class="px-3 py-1.5 rounded-lg text-sm <?= $on ? 'bg-stone-950 text-white' : 'bg-white text-stone-700 hover:bg-stone-200' ?>">
      <?= e($label) ?> <span class="<?= $on ? 'text-stone-400' : 'text-stone-400' ?>"><?= $n ?></span></a>
  <?php endforeach; ?>
  <form method="get" class="flex gap-2 ml-auto">
    <input type="hidden" name="kind" value="<?= e($kind) ?>">
    <input name="q" value="<?= e($q) ?>" placeholder="Name, company, address or subject"
           class="border rounded-lg px-3 py-1.5 text-sm w-64 max-w-full">
    <button class="bg-emerald-700 text-white text-sm px-3 py-1.5 rounded-lg hover:bg-emerald-800">Search</button>
    <?php if ($q !== ''): ?><a href="<?= e(em_url(['q' => '', 'p' => 1])) ?>" class="text-sm text-stone-500 px-2 py-1.5 hover:underline">Clear</a><?php endif; ?>
  </form>
</div>

<div class="bg-white rounded-2xl shadow overflow-hidden">
  <div class="overflow-x-auto">
  <table class="w-full text-sm">
    <thead class="bg-stone-50 text-stone-500 text-xs uppercase tracking-wide">
      <tr>
        <th class="text-left px-4 py-3 font-semibold">Sent</th>
        <th class="text-left px-4 py-3 font-semibold">To</th>
        <th class="text-left px-4 py-3 font-semibold">Subject</th>
        <th class="text-left px-4 py-3 font-semibold">Result</th>
        <th class="text-left px-4 py-3 font-semibold">Portfolio</th>
      </tr>
    </thead>
    <tbody class="divide-y divide-stone-100">
    <?php foreach ($rows as $r):
      [$kindLabel, $kindCls] = em_kind((string)$r['subject']);
      $ok = $r['status'] === 'sent'; ?>
      <tr class="<?= $ok ? '' : 'bg-red-50/60' ?>">
        <td class="px-4 py-3 whitespace-nowrap text-stone-500"><?= e(substr((string)$r['sent_at'], 0, 16)) ?></td>
        <td class="px-4 py-3">
          <?php if ($r['lead_id']): ?>
            <a class="font-semibold hover:underline" href="/admin/lead.php?id=<?= (int)$r['lead_id'] ?>"><?= e($r['lead_name'] ?: ('#' . $r['lead_id'])) ?></a>
            <?php if ($r['lead_company']): ?><span class="text-stone-500"> &middot; <?= e($r['lead_company']) ?></span><?php endif; ?>
          <?php else: ?>
            <span class="text-stone-400">no lead row</span>
          <?php endif; ?>
          <div class="text-xs text-stone-400 break-all"><?= e($r['recipient']) ?></div>
          <?php if ((int)$r['unsubscribed'] === 1): ?><span class="inline-block mt-1 text-[11px] px-1.5 py-0.5 rounded bg-amber-100 text-amber-800">unsubscribed</span><?php endif; ?>
          <?php if ((int)$r['bounced'] === 1): ?><span class="inline-block mt-1 text-[11px] px-1.5 py-0.5 rounded bg-red-100 text-red-800">bounced</span><?php endif; ?>
        </td>
        <td class="px-4 py-3">
          <span class="inline-block text-[11px] px-1.5 py-0.5 rounded <?= $kindCls ?>"><?= e($kindLabel) ?></span>
          <div class="mt-1"><?= e(em_subject((string)$r['subject'])) ?></div>
        </td>
        <td class="px-4 py-3 whitespace-nowrap">
          <?php if ($ok): ?>
            <span class="text-emerald-700 font-semibold">Sent</span>
          <?php else: ?>
            <span class="text-red-600 font-semibold">Failed</span>
            <?php if ($r['error']): ?><div class="text-xs text-red-500 max-w-xs break-words"><?= e(mb_substr((string)$r['error'], 0, 160)) ?></div><?php endif; ?>
          <?php endif; ?>
        </td>
        <td class="px-4 py-3 whitespace-nowrap">
          <?php if ($r['pf_seen']): ?>
            <span class="text-emerald-700 font-semibold">Opened</span>
            <div class="text-xs text-stone-400"><?= (int)$r['pf_visits'] ?> visit<?= (int)$r['pf_visits'] === 1 ? '' : 's' ?> &middot; <?= e(substr((string)$r['pf_seen'], 0, 10)) ?></div>
          <?php else: ?>
            <span class="text-stone-300">&mdash;</span>
          <?php endif; ?>
        </td>
      </tr>
    <?php endforeach; if (!$rows): ?>
      <tr><td colspan="5" class="px-4 py-10 text-center text-stone-400">Nothing matches that filter.</td></tr>
    <?php endif; ?>
    </tbody>
  </table>
  </div>
</div>

<?php if ($pages > 1): ?>
<div class="flex items-center justify-between mt-4 text-sm">
  <div class="text-stone-500">Page <?= $page ?> of <?= $pages ?> &middot; <?= number_format($total) ?> rows</div>
  <div class="flex gap-2">
    <?php if ($page > 1): ?><a class="px-3 py-1.5 bg-white rounded-lg shadow hover:bg-stone-200" href="<?= e(em_url(['p' => $page - 1])) ?>">Newer</a><?php endif; ?>
    <?php if ($page < $pages): ?><a class="px-3 py-1.5 bg-white rounded-lg shadow hover:bg-stone-200" href="<?= e(em_url(['p' => $page + 1])) ?>">Older</a><?php endif; ?>
  </div>
</div>
<?php endif; ?>

<p class="text-xs text-stone-500 mt-6 leading-relaxed">
  &ldquo;Sent&rdquo; means Resend accepted the message. Whether a mailbox actually
  received it, bounced it or filed it as spam is Resend&rsquo;s record, not ours
  &mdash; see <a class="underline hover:text-emerald-700" href="https://resend.com/emails" target="_blank" rel="noopener">resend.com/emails</a>.
  These messages are sent through Resend&rsquo;s API, so they do <strong>not</strong>
  appear in the info@fabrioza.com Sent folder. Replies do arrive in that mailbox as normal.
  &ldquo;Opened&rdquo; means this lead reached the private portfolio &mdash; matched by the
  address they signed in with, or by the personal link they used. Someone who signs in with
  a brand-new address through a link made before the current labelling shows a dash here;
  <a class="underline hover:text-emerald-700" href="/admin/portfolio.php">Portfolio</a> has the full visitor list.
</p>
<?php adm_foot();
