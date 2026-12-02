<?php
/**
 * Client-side JavaScript errors, as reported by assets/error-tracker.js.
 *
 * This page exists because a table nobody looks at is the same as no table.
 * One row per distinct fault, newest activity first, with a count of how
 * often it has happened and a Resolve button that hides it until it recurs
 * (the collector sets resolved = 0 again on the next sighting, so marking
 * something fixed is a claim the site will check for you).
 */
require __DIR__ . '/_lib.php';
adm_require_login();
$db = crm_db();

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    adm_check_csrf();
    $fp  = (string)($_POST['fingerprint'] ?? '');
    $act = (string)($_POST['action'] ?? '');
    if ($fp !== '' && in_array($act, ['resolve', 'reopen', 'delete'], true)) {
        if ($act === 'delete') {
            $db->prepare('DELETE FROM client_errors WHERE fingerprint = ?')->execute([$fp]);
        } else {
            $db->prepare('UPDATE client_errors SET resolved = ? WHERE fingerprint = ?')
               ->execute([$act === 'resolve' ? 1 : 0, $fp]);
        }
        adm_audit($db, 'client_error_' . $act, null);
    }
    header('Location: /admin/errors.php' . ($act === 'reopen' ? '?show=resolved' : ''));
    exit;
}

$showResolved = (($_GET['show'] ?? '') === 'resolved');
$rows = $db->query(
    'SELECT * FROM client_errors WHERE resolved = ' . ($showResolved ? '1' : '0') .
    ' ORDER BY last_seen DESC LIMIT 200')->fetchAll();
$openCount = (int)$db->query('SELECT COUNT(*) FROM client_errors WHERE resolved = 0')->fetchColumn();
$totalSeen = (int)$db->query('SELECT COALESCE(SUM(seen),0) FROM client_errors WHERE resolved = 0')->fetchColumn();

adm_head('JavaScript errors');
?>
<div class="flex items-center justify-between mb-5">
  <div>
    <h1 class="text-xl font-bold">JavaScript errors</h1>
    <p class="text-sm text-stone-500 mt-1">
      What actually broke in a visitor's browser. One row per distinct fault,
      not per occurrence.
    </p>
  </div>
  <div class="flex gap-2 text-sm">
    <a class="px-3 py-2 rounded <?= $showResolved ? 'bg-white border border-stone-300' : 'bg-stone-900 text-white' ?>"
       href="/admin/errors.php">Open (<?= $openCount ?>)</a>
    <a class="px-3 py-2 rounded <?= $showResolved ? 'bg-stone-900 text-white' : 'bg-white border border-stone-300' ?>"
       href="/admin/errors.php?show=resolved">Resolved</a>
  </div>
</div>

<?php if (!$showResolved): ?>
<div class="grid grid-cols-2 gap-3 mb-5">
  <div class="bg-white border border-stone-200 rounded p-4">
    <div class="text-2xl font-bold"><?= $openCount ?></div>
    <div class="text-xs uppercase tracking-wide text-stone-500">distinct faults open</div>
  </div>
  <div class="bg-white border border-stone-200 rounded p-4">
    <div class="text-2xl font-bold"><?= number_format($totalSeen) ?></div>
    <div class="text-xs uppercase tracking-wide text-stone-500">times they have happened</div>
  </div>
</div>
<?php endif; ?>

<?php if (!$rows): ?>
  <div class="bg-white border border-stone-200 rounded p-8 text-center text-stone-600">
    <p class="font-semibold mb-1">Nothing here.</p>
    <p class="text-sm">
      <?= $showResolved
        ? 'No faults have been marked resolved yet.'
        : 'No JavaScript errors have been reported. That is the good outcome &mdash; '
          . 'but it is also what an unwired tracker looks like, so if you want to be '
          . 'sure it is listening, open any page and run <code class="bg-stone-100 px-1">'
          . 'null.x</code> in the browser console.' ?>
    </p>
  </div>
<?php else: ?>
<div class="space-y-3">
<?php foreach ($rows as $r): ?>
  <div class="bg-white border border-stone-200 rounded p-4">
    <div class="flex items-start justify-between gap-4">
      <div class="min-w-0">
        <div class="flex items-center gap-2 flex-wrap">
          <span class="text-[10px] uppercase tracking-wider px-2 py-0.5 rounded
            <?= $r['kind'] === 'unhandledrejection' ? 'bg-amber-100 text-amber-800'
               : ($r['kind'] === 'resource' ? 'bg-sky-100 text-sky-800'
               : 'bg-rose-100 text-rose-800') ?>"><?= e($r['kind']) ?></span>
          <span class="text-xs text-stone-500">
            seen <strong><?= (int)$r['seen'] ?></strong>&times; &middot;
            last <?= e($r['last_seen']) ?> UTC &middot;
            first <?= e($r['first_seen']) ?> UTC
          </span>
        </div>
        <p class="font-mono text-sm mt-2 break-words"><?= e($r['message']) ?></p>
        <?php if ($r['source']): ?>
          <p class="text-xs text-stone-500 mt-1 break-all">
            <?= e($r['source']) ?><?= $r['line'] ? ':' . (int)$r['line'] : '' ?><?= $r['col'] ? ':' . (int)$r['col'] : '' ?>
          </p>
        <?php endif; ?>
        <p class="text-xs text-stone-500 mt-1">
          on <a class="underline" href="<?= e($r['page']) ?>" target="_blank" rel="noopener"><?= e($r['page'] ?: '/') ?></a>
        </p>
        <?php if ($r['stack']): ?>
          <details class="mt-2">
            <summary class="text-xs text-stone-600 cursor-pointer">Stack</summary>
            <pre class="text-[11px] bg-stone-50 border border-stone-200 rounded p-2 mt-1 overflow-x-auto whitespace-pre-wrap"><?= e($r['stack']) ?></pre>
          </details>
        <?php endif; ?>
        <?php if ($r['user_agent']): ?>
          <p class="text-[11px] text-stone-400 mt-2 break-all"><?= e($r['user_agent']) ?></p>
        <?php endif; ?>
      </div>
      <div class="flex flex-col gap-2 shrink-0">
        <form method="post">
          <?= adm_csrf_field() ?>
          <input type="hidden" name="fingerprint" value="<?= e($r['fingerprint']) ?>">
          <input type="hidden" name="action" value="<?= $showResolved ? 'reopen' : 'resolve' ?>">
          <button class="text-xs px-3 py-2 rounded bg-stone-900 text-white w-full">
            <?= $showResolved ? 'Reopen' : 'Resolve' ?>
          </button>
        </form>
        <form method="post" onsubmit="return confirm('Delete this error record? It will come back if the fault happens again.')">
          <?= adm_csrf_field() ?>
          <input type="hidden" name="fingerprint" value="<?= e($r['fingerprint']) ?>">
          <input type="hidden" name="action" value="delete">
          <button class="text-xs px-3 py-2 rounded border border-stone-300 w-full">Delete</button>
        </form>
      </div>
    </div>
  </div>
<?php endforeach; ?>
</div>
<p class="text-xs text-stone-500 mt-4">
  Resolving hides a fault until it happens again &mdash; the next report reopens it,
  so "fixed" is a claim the site checks rather than a label.
</p>
<?php endif; ?>
<?php adm_foot();
