<?php
/**
 * Admin -> Portfolio: password, personal client links, visitors and activity.
 * Reuses _lib.php for auth, CSRF, audit and layout - no second admin surface.
 */
require __DIR__ . '/_lib.php';
require_once __DIR__ . '/../api/portfolio_lib.php';

adm_require_login();
adm_check_csrf();

$db = crm_db();
pf_migrate($db);

/* ---------- CSV export (before any output) ----------------------------- */
if (($_GET['export'] ?? '') === 'visitors') {
    $rows = $db->query('SELECT v.*,
        (SELECT COUNT(*) FROM portfolio_activity a WHERE a.visitor_id = v.id) AS events,
        (SELECT GROUP_CONCAT(DISTINCT a.detail) FROM portfolio_activity a
          WHERE a.visitor_id = v.id AND a.event = "category_view") AS categories
        FROM portfolio_visitors v ORDER BY v.last_seen DESC')->fetchAll(PDO::FETCH_ASSOC);
    header('Content-Type: text/csv; charset=utf-8');
    header('Content-Disposition: attachment; filename="portfolio-visitors-' . date('Y-m-d') . '.csv"');
    $out = fopen('php://output', 'w');
    fputcsv($out, ['ID','Name','Email','Company','Country','IP country','WhatsApp',
                   'First visit','Last visit','Visits','Events','Categories opened','Lead ID']);
    foreach ($rows as $r) {
        fputcsv($out, [$r['id'],$r['name'],$r['email'],$r['company'],$r['country'],
            $r['ip_country'],$r['whatsapp'],$r['first_seen'],$r['last_seen'],
            $r['visits'],$r['events'],$r['categories'],$r['lead_id']]);
    }
    fclose($out);
    adm_audit($db, 'portfolio_visitors_export', null);
    exit;
}

/* ---------- actions ----------------------------------------------------- */
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $do = (string)($_POST['do'] ?? '');

    if ($do === 'password') {
        $p1 = (string)($_POST['p1'] ?? '');
        $p2 = (string)($_POST['p2'] ?? '');
        $exp = trim((string)($_POST['expires'] ?? ''));
        if (strlen($p1) < 8)        { $_SESSION['flash'] = 'Cannot save: the password must be at least 8 characters.'; }
        elseif ($p1 !== $p2)        { $_SESSION['flash'] = 'Cannot save: the two passwords do not match.'; }
        else {
            pf_password_change($db, $p1, $exp ?: null);
            adm_audit($db, 'portfolio_password_change', null);
            $_SESSION['flash'] = 'Portfolio password updated' . ($exp ? ", expires $exp." : '.');
        }
    }
    elseif ($do === 'token_new') {
        $label = trim((string)($_POST['label'] ?? ''));
        $exp   = trim((string)($_POST['t_expires'] ?? ''));
        if ($label === '') { $_SESSION['flash'] = 'Cannot create: give the link a label so you know who it is for.'; }
        else {
            $t = pf_token_create($db, $label, $exp ?: null);
            adm_audit($db, 'portfolio_token_create', null);
            $_SESSION['flash'] = 'Link created: https://fabrioza.com/portfolio?key=' . $t;
        }
    }
    elseif ($do === 'token_revoke') {
        $db->prepare('UPDATE portfolio_tokens SET revoked_at = CURRENT_TIMESTAMP WHERE id = ?')
           ->execute([(int)($_POST['id'] ?? 0)]);
        adm_audit($db, 'portfolio_token_revoke', null);
        $_SESSION['flash'] = 'Link revoked.';
    }
    elseif ($do === 'visitor_revoke' || $do === 'visitor_restore') {
        /* Withdraws access from ONE PERSON, however they got in - the shared
           password or any link. Revoking the link they used would also lock
           out everyone else holding that link, which is usually not what is
           wanted when a single buyer turns out to be a competitor. */
        $vid = (int)($_POST['id'] ?? 0);
        $rev = ($do === 'visitor_revoke');
        if ($vid > 0) {
            pf_visitor_revoke($db, $vid, $rev);
            adm_audit($db, $rev ? 'portfolio_visitor_revoke' : 'portfolio_visitor_restore', null);
            $_SESSION['flash'] = $rev
                ? 'Access removed. They are signed out on their next click; any image already on their screen stays readable for up to 15 minutes, then stops.'
                : 'Access restored. They will have to sign in again.';
        }
    }
    elseif ($do === 'unhide') {
        $db->prepare('DELETE FROM portfolio_hidden WHERE path = ?')->execute([(string)($_POST['path'] ?? '')]);
        $_SESSION['flash'] = 'Item is visible again.';
    }
    header('Location: /admin/portfolio.php');
    exit;
}

/* ---------- data -------------------------------------------------------- */
$hasPass  = pf_password_set($db);
$passExp  = pf_get($db, 'password_expires');
$passSet  = pf_get($db, 'password_hash') ? $db->query(
    "SELECT updated_at FROM portfolio_settings WHERE k='password_hash'")->fetchColumn() : null;
$tokens   = $db->query('SELECT * FROM portfolio_tokens ORDER BY created_at DESC LIMIT 100')->fetchAll(PDO::FETCH_ASSOC);
$visitors = $db->query('SELECT v.*,
    (SELECT COUNT(*) FROM portfolio_activity a WHERE a.visitor_id=v.id) AS events,
    (SELECT COUNT(DISTINCT a.detail) FROM portfolio_activity a
      WHERE a.visitor_id=v.id AND a.event="category_view") AS cats
    FROM portfolio_visitors v ORDER BY v.last_seen DESC LIMIT 300')->fetchAll(PDO::FETCH_ASSOC);
$hidden   = $db->query('SELECT * FROM portfolio_hidden ORDER BY hidden_at DESC')->fetchAll(PDO::FETCH_ASSOC);

adm_head('Portfolio');
$C = adm_csrf_field();
?>
<h1 class="text-xl font-bold mb-1">Private portfolio</h1>
<p class="text-sm text-stone-600 mb-2">Password, personal client links, and who has viewed what.</p>
<!-- Two different things are called "Portfolio": this control panel at
     /admin/portfolio.php, and the gallery a buyer sees at /portfolio.
     The top nav points here, so without this link there is no way to
     reach the gallery from the admin at all - you have to type the URL. -->
<p class="text-sm mb-6"><a class="text-emerald-700 underline" href="/portfolio" target="_blank" rel="noopener">Open the gallery buyers see &rarr;</a> <span class="text-stone-500">(opens in a new tab; you will be asked for the access password, same as a client)</span></p>

<section class="bg-white border rounded-xl p-5 mb-6">
  <h2 class="font-semibold mb-1">Access password</h2>
  <p class="text-sm text-stone-600 mb-4">
    <?= $hasPass ? 'Set ' . e(substr((string)$passSet, 0, 16)) : 'No password set yet — the portfolio cannot be opened with a password until you set one.' ?>
    <?= $passExp ? ' · expires ' . e($passExp) : ($hasPass ? ' · no expiry' : '') ?>
  </p>
  <form method="post" class="grid gap-3 sm:grid-cols-4 items-end">
    <?= $C ?><input type="hidden" name="do" value="password">
    <label class="text-sm">New password
      <input name="p1" type="password" required minlength="8" class="mt-1 w-full border rounded-lg px-3 py-2"></label>
    <label class="text-sm">Repeat it
      <input name="p2" type="password" required minlength="8" class="mt-1 w-full border rounded-lg px-3 py-2"></label>
    <label class="text-sm">Expires <span class="text-stone-400">(optional)</span>
      <input name="expires" type="date" class="mt-1 w-full border rounded-lg px-3 py-2"></label>
    <button class="bg-emerald-700 hover:bg-emerald-800 text-white rounded-lg px-4 py-2 text-sm font-semibold">Save</button>
  </form>
  <p class="text-xs text-stone-500 mt-3">Stored as a bcrypt hash. It is never shown again, here or anywhere else.</p>
</section>

<section class="bg-white border rounded-xl p-5 mb-6">
  <h2 class="font-semibold mb-1">Personal client links</h2>
  <p class="text-sm text-stone-600 mb-4">A link that skips the password. The client still gives their name and email, so you still get the lead.</p>
  <form method="post" class="grid gap-3 sm:grid-cols-4 items-end mb-5">
    <?= $C ?><input type="hidden" name="do" value="token_new">
    <label class="text-sm sm:col-span-2">Who is it for
      <input name="label" required placeholder="e.g. Acme Apparel — Jane" class="mt-1 w-full border rounded-lg px-3 py-2"></label>
    <label class="text-sm">Expires <span class="text-stone-400">(optional)</span>
      <input name="t_expires" type="date" class="mt-1 w-full border rounded-lg px-3 py-2"></label>
    <button class="bg-stone-900 hover:bg-stone-800 text-white rounded-lg px-4 py-2 text-sm font-semibold">Create link</button>
  </form>
  <?php if (!$tokens): ?><p class="text-sm text-stone-500">No links yet.</p><?php else: ?>
  <div class="overflow-x-auto"><table class="w-full text-sm">
    <thead class="text-left text-stone-500 border-b"><tr>
      <th class="py-2">For</th><th>Link</th><th>Created</th><th>Expires</th><th>Uses</th><th>Last used</th><th></th></tr></thead>
    <tbody>
    <?php foreach ($tokens as $t):
      $dead = $t['revoked_at'] || ($t['expires_at'] && strtotime($t['expires_at'].' 23:59:59') < time()); ?>
      <tr class="border-b <?= $dead ? 'text-stone-400' : '' ?>">
        <td class="py-2"><?= e($t['label']) ?></td>
        <td class="font-mono text-xs break-all">/portfolio?key=<?= e($t['token']) ?></td>
        <td><?= e(substr((string)$t['created_at'],0,10)) ?></td>
        <td><?= $t['revoked_at'] ? 'revoked' : e($t['expires_at'] ?: '—') ?></td>
        <td><?= (int)$t['uses'] ?></td>
        <td><?= e(substr((string)$t['last_used_at'],0,16) ?: '—') ?></td>
        <td class="text-right"><?php if (!$dead): ?>
          <form method="post" onsubmit="return confirm('Revoke this link? Anyone holding it loses access immediately.')">
            <?= $C ?><input type="hidden" name="do" value="token_revoke">
            <input type="hidden" name="id" value="<?= (int)$t['id'] ?>">
            <button class="text-red-700 hover:underline text-xs">Revoke</button></form>
        <?php endif; ?></td>
      </tr>
    <?php endforeach; ?>
    </tbody></table></div>
  <?php endif; ?>
</section>

<section class="bg-white border rounded-xl p-5 mb-6">
  <div class="flex items-center justify-between mb-4">
    <h2 class="font-semibold">Visitors <span class="text-stone-400 font-normal text-sm">(<?= count($visitors) ?>)</span></h2>
    <a href="?export=visitors" class="text-sm text-emerald-700 hover:underline">Export CSV</a>
  </div>
  <?php if (!$visitors): ?><p class="text-sm text-stone-500">Nobody has opened the portfolio yet.</p><?php else: ?>
  <div class="overflow-x-auto"><table class="w-full text-sm">
    <thead class="text-left text-stone-500 border-b"><tr>
      <th class="py-2">Name</th><th>Email</th><th>Company</th><th>Country</th>
      <th>First</th><th>Last</th><th>Visits</th><th>Categories</th><th>Lead</th>
      <th class="text-right">Access</th></tr></thead>
    <tbody>
    <?php foreach ($visitors as $v): ?>
      <tr class="border-b<?= !empty($v['revoked_at']) ? ' bg-red-50 text-stone-400' : '' ?>">
        <td class="py-2 font-medium"><?= e($v['name']) ?></td>
        <td><?= e($v['email']) ?></td>
        <td><?= e($v['company'] ?: '—') ?></td>
        <td><?= e($v['country']) ?><?= $v['ip_country'] && $v['ip_country'] !== $v['country']
              ? ' <span class="text-amber-600" title="IP suggests a different country">('.e($v['ip_country']).')</span>' : '' ?></td>
        <td><?= e(substr((string)$v['first_seen'],0,10)) ?></td>
        <td><?= e(substr((string)$v['last_seen'],0,16)) ?></td>
        <td><?= (int)$v['visits'] ?></td>
        <td><?= (int)$v['cats'] ?></td>
        <td><?= $v['lead_id'] ? '<a class="text-emerald-700 hover:underline" href="/admin/lead.php?id='.(int)$v['lead_id'].'">#'.(int)$v['lead_id'].'</a>' : '—' ?></td>
        <td class="text-right whitespace-nowrap">
          <?php if (!empty($v['revoked_at'])): ?>
            <span class="text-red-600 text-xs mr-2" title="Removed <?= e(substr((string)$v['revoked_at'],0,16)) ?>">No access</span>
            <form method="post" class="inline">
              <?= $C ?><input type="hidden" name="do" value="visitor_restore">
              <input type="hidden" name="id" value="<?= (int)$v['id'] ?>">
              <button class="text-emerald-700 hover:underline text-xs">Restore</button>
            </form>
          <?php else: ?>
            <form method="post" class="inline"
                  onsubmit="return confirm('Remove portfolio access for <?= e(addslashes($v['name'])) ?>?\n\nThey are signed out on their next click and cannot sign in again, by password or by link.')">
              <?= $C ?><input type="hidden" name="do" value="visitor_revoke">
              <input type="hidden" name="id" value="<?= (int)$v['id'] ?>">
              <button class="text-red-600 hover:underline text-xs">Remove access</button>
            </form>
          <?php endif; ?>
        </td>
      </tr>
    <?php endforeach; ?>
    </tbody></table></div>
  <?php endif; ?>
</section>

<?php if ($hidden): ?>
<section class="bg-white border rounded-xl p-5">
  <h2 class="font-semibold mb-3">Hidden media <span class="text-stone-400 font-normal text-sm">(<?= count($hidden) ?>)</span></h2>
  <table class="w-full text-sm"><tbody>
  <?php foreach ($hidden as $h): ?>
    <tr class="border-b"><td class="py-2 font-mono text-xs break-all"><?= e($h['path']) ?></td>
      <td><?= e($h['reason'] ?: '') ?></td>
      <td class="text-right"><form method="post"><?= $C ?>
        <input type="hidden" name="do" value="unhide">
        <input type="hidden" name="path" value="<?= e($h['path']) ?>">
        <button class="text-emerald-700 hover:underline text-xs">Show again</button></form></td></tr>
  <?php endforeach; ?>
  </tbody></table>
</section>
<?php endif; ?>
<?php adm_foot();
