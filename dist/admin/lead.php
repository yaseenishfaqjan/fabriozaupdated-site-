<?php
require __DIR__ . '/_lib.php';
require __DIR__ . '/../api/uploads.php';   // lead attachments
require_once __DIR__ . '/../api/portfolio_lib.php';  // this lead's private link
adm_require_login();
$db = crm_db();
$id = (int)($_GET['id'] ?? $_POST['lead_id'] ?? 0);

/* ---- POST actions ---- */
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    adm_check_csrf();
    $act = $_POST['action'] ?? '';
    if ($act === 'delete') {                       // GDPR right to erasure: hard delete
        // Files live on disk outside the DB; erasure has to reach them too.
        crm_delete_lead_files($db, $id);
        $db->prepare('DELETE FROM leads WHERE id = ?')->execute([$id]);
        adm_audit($db, 'lead_deleted', $id);       // no PII in the audit log
        header('Location: /admin/leads.php'); exit;
    }
    if ($act === 'update') {
        $st = in_array($_POST['status'] ?? '', ADM_STATUSES, true) ? $_POST['status'] : 'new';
        $fu = preg_match('/^\d{4}-\d{2}-\d{2}$/', $_POST['next_follow_up'] ?? '') ? $_POST['next_follow_up'] : null;
        $as = mb_substr(trim((string)($_POST['assigned_to'] ?? '')), 0, 80);
        // Blank stays NULL, never 0: "we did not record it" and "it was
        // worth nothing" are different facts and the reports show them apart.
        // Strip $ , and spaces so pasting "$4,500" from an invoice works.
        $ovRaw = trim((string)($_POST['order_value'] ?? ''));
        $ov = null;
        if ($ovRaw !== '' && preg_match('/^[$ ,]*[0-9][0-9, ]*(\.[0-9]{1,2})?[$ ]*$/', $ovRaw)) {
            $n = (float)str_replace(['$', ',', ' '], '', $ovRaw);
            if ($n >= 0 && $n <= 10000000) { $ov = $n; }
        }
        $old = $db->prepare('SELECT status, order_value FROM leads WHERE id = ?');
        $old->execute([$id]); $oldRow = $old->fetch(); $oldSt = $oldRow['status'];
        $db->prepare('UPDATE leads SET status = ?, next_follow_up = ?, assigned_to = ?, order_value = ? WHERE id = ?')
           ->execute([$st, $fu, $as !== '' ? $as : null, $ov, $id]);
        if ($oldSt !== $st) { adm_audit($db, "status_changed:$st", $id); }
        // Audited without the figure - the audit log deliberately holds no
        // business data, same rule the PII entries follow.
        if ((string)$oldRow['order_value'] !== (string)$ov) { adm_audit($db, 'order_value_changed', $id); }
    }
    if ($act === 'log_reply') {
        // lead replied to an auto-mail: promote to quoted + stop sequences
        $db->prepare("UPDATE leads SET status = 'quoted', sequences_paused = 1 WHERE id = ?")->execute([$id]);
        $db->prepare('INSERT INTO notes (lead_id, author, body) VALUES (?,?,?)')
           ->execute([$id, getenv('ADMIN_USER') ?: 'admin', 'Reply received - moved to quoted, sequences paused']);
        adm_audit($db, 'reply_received', $id);
    }
    if ($act === 'resend_notify') {
        // Re-send the internal "new lead" notification. Used when the original
        // send failed (bad SMTP password, server unreachable) - the lead itself
        // was always saved, only the mail failed. Uses the SAME shared mailer as
        // the public form so there is one implementation, never a second copy.
        require_once __DIR__ . '/../api/mailer.php';
        $r = $db->prepare('SELECT * FROM leads WHERE id = ?'); $r->execute([$id]); $LD = $r->fetch();
        if ($LD) {
            $cfg = fab_smtp_config();
            $subject = 'New Lead #' . $id . ': ' . ($LD['form_type'] ?: 'Enquiry') . ' - ' . $LD['name'];
            $body = buildNotificationEmail($id, $LD['form_type'], $LD['name'], $LD['email'],
                        $LD['company'], $LD['country'], $LD['product_type'], $LD['quantity'],
                        $LD['message'], $LD['source'] ?? '', $LD['source_page'] ?? '');
            if ($cfg['pass'] === '') {
                $_SESSION['flash'] = 'Cannot resend: SMTP_PASS is not configured on the server.';
            } else {
                $okAny = false; $errs = [];
                foreach (fab_mail_to() as $to) {
                    // retrySmtp=false: an admin is watching the browser, and the
                    // SMTP fallback's 3 x 8s timeouts + 2 x 3s delays = a 30-second
                    // hang. A persistent fault will not fix itself on retry, and a
                    // transient one is one more click away. Resend, when configured,
                    // answers in well under a second either way.
                    [$sent, $err] = fab_send($to, 'FABRIOZA Leads', $subject, $body,
                                             $LD['email'], $LD['name'], false);
                    logEmail($db, $id, $to, $subject . ' (resent)', $sent, $err);
                    if ($sent) { $okAny = true; } else { $errs[] = $to . ': ' . $err; }
                }
                $_SESSION['flash'] = $okAny
                    ? 'Notification resent to ' . implode(', ', fab_mail_to()) . '.'
                    : 'Resend failed - ' . implode(' | ', $errs);
                adm_audit($db, $okAny ? 'notification_resent' : 'notification_resend_failed', $id);
            }
        }
    }
    if ($act === 'note' && trim((string)($_POST['body'] ?? '')) !== '') {
        $db->prepare('INSERT INTO notes (lead_id, author, body) VALUES (?,?,?)')
           ->execute([$id, getenv('ADMIN_USER') ?: 'admin', mb_substr(trim($_POST['body']), 0, 4000)]);
        adm_audit($db, 'note_added', $id);
    }
    header("Location: /admin/lead.php?id=$id"); exit;
}

$st = $db->prepare('SELECT * FROM leads WHERE id = ?'); $st->execute([$id]);
$L = $st->fetch();
if (!$L) { http_response_code(404); adm_head('Not found'); echo '<p>Lead not found. <a class="text-emerald-700" href="/admin/leads.php">Back</a></p>'; adm_foot(); exit; }
$notes = $db->prepare('SELECT * FROM notes WHERE lead_id = ? ORDER BY created_at DESC'); $notes->execute([$id]); $notes = $notes->fetchAll();
$emails = $db->prepare('SELECT * FROM email_log WHERE lead_id = ? ORDER BY sent_at DESC'); $emails->execute([$id]); $emails = $emails->fetchAll();

/* This lead's private portfolio link. Read-only: the admin page reports what
   exists, it does not mint keys - creating one here would hand a key to a lead
   that pf_lead_may_get_link() deliberately excludes. */
$pfTok = $pfWhy = null;
try {
    pf_migrate($db);
    $pfTok = pf_lead_token($db, (int)$id, (string)($L['email'] ?? ''));
    if (!$pfTok) { [, $pfWhy] = pf_lead_may_get_link($db, is_array($L) ? $L : []); }
} catch (Throwable $e) { $pfWhy = 'lookup failed: ' . $e->getMessage(); }
$files = $db->prepare('SELECT * FROM lead_files WHERE lead_id = ? ORDER BY uploaded_at'); $files->execute([$id]); $files = $files->fetchAll();

$PIPE = ['new' => 'New', 'quoted' => 'Quoted', 'sample' => 'Sample', 'trial' => 'Trial', 'bulk_negotiation' => 'Bulk', 'won' => 'Won'];
$stageIdx = array_search($L['status'], array_keys($PIPE), true);

adm_head('Lead #' . $L['id']);
?>
<div class="flex items-center justify-between mb-5">
  <h1 class="text-2xl font-bold">#<?= $L['id'] ?> &middot; <?= e($L['name']) ?> <?= adm_badge($L['status']) ?>
    <?php if ($L['lead_score'] >= 35): ?><span class="text-emerald-700 text-base font-extrabold ml-2">score <?= $L['lead_score'] ?> &#9733;</span><?php endif; ?></h1>
  <a class="text-sm text-stone-500 hover:underline" href="/admin/leads.php">&larr; All leads</a>
</div>

<!-- pipeline indicator -->
<div class="flex items-center gap-1 mb-6 overflow-x-auto">
  <?php $i = 0; foreach ($PIPE as $key => $label):
      $done = $stageIdx !== false && $i <= $stageIdx; ?>
    <div class="flex items-center gap-1">
      <div class="px-3 py-1.5 rounded-full text-xs font-bold <?= $done ? 'bg-emerald-700 text-white' : 'bg-stone-200 text-stone-500' ?>"><?= $label ?></div>
      <?php if ($key !== 'won'): ?><div class="w-5 h-0.5 <?= $done ? 'bg-emerald-700' : 'bg-stone-300' ?>"></div><?php endif; ?>
    </div>
  <?php $i++; endforeach; ?>
  <?php if ($L['status'] === 'lost'): ?><div class="ml-2"><?= adm_badge('lost') ?></div><?php endif; ?>
</div>

<div class="grid md:grid-cols-3 gap-6">
  <div class="md:col-span-2 space-y-6">
    <div class="bg-white rounded-2xl shadow p-6">
      <h2 class="font-bold mb-4">Lead details</h2>
      <dl class="grid grid-cols-2 gap-x-6 gap-y-2 text-sm">
        <?php foreach (['email' => 'Email', 'company' => 'Company', 'country' => 'Country',
            'product_type' => 'Product', 'quantity' => 'Quantity', 'form_type' => 'Form',
            'source_page' => 'Page', 'utm_source' => 'UTM source', 'utm_medium' => 'UTM medium',
            'utm_campaign' => 'UTM campaign', 'created_at' => 'Created', 'gdpr_consent_ts' => 'Consent at'] as $k => $lab):
            if ((string)$L[$k] === '') { continue; } ?>
          <dt class="text-stone-400"><?= $lab ?></dt><dd class="font-medium break-all"><?= e($L[$k]) ?></dd>
        <?php endforeach; ?>
      </dl>
      <?php if ($L['message']): ?>
        <div class="mt-4 p-4 bg-stone-50 rounded-xl text-sm whitespace-pre-wrap"><?= e($L['message']) ?></div>
      <?php endif; ?>
      <div class="mt-4 flex flex-wrap gap-2 items-center">
        <a class="inline-block text-sm bg-emerald-700 text-white px-4 py-2 rounded-lg hover:bg-emerald-800"
           href="mailto:<?= e($L['email']) ?>?subject=Re: your FABRIOZA enquiry">Reply by email</a>
        <form method="post" class="inline"><?= adm_csrf_field() ?>
          <input type="hidden" name="action" value="log_reply"><input type="hidden" name="lead_id" value="<?= $id ?>">
          <button class="text-sm border border-emerald-700 text-emerald-800 px-4 py-2 rounded-lg hover:bg-emerald-50">Log reply received</button>
        </form>
        <?php if (!empty($L['sequences_paused'])): ?>
          <span class="text-xs bg-stone-200 text-stone-600 px-2 py-1 rounded-full font-semibold">auto follow-ups paused</span>
        <?php endif; ?>
      </div>
    </div>

    <div class="bg-white rounded-2xl shadow p-6">
      <h2 class="font-bold mb-4">Attachments</h2>
      <?php foreach ($files as $f):
            $missing = !is_file(crm_upload_path($f)); ?>
        <div class="border-t py-2 text-sm flex justify-between items-center gap-3">
          <span class="truncate">
            <?= e($f['orig_name']) ?>
            <span class="text-stone-400">&middot; <?= e(crm_format_bytes((int)$f['size_bytes'])) ?>
            &middot; <?= e($f['uploaded_at']) ?></span>
          </span>
          <?php if ($missing): ?>
            <span class="text-xs text-red-700 whitespace-nowrap">file missing on disk</span>
          <?php else: ?>
            <a href="file.php?id=<?= (int)$f['id'] ?>"
               class="bg-stone-900 text-white px-3 py-1 rounded-lg text-xs whitespace-nowrap">Download</a>
          <?php endif; ?>
        </div>
      <?php endforeach; if (!$files) { echo '<p class="text-sm text-stone-400">No files attached to this enquiry.</p>'; } ?>
    </div>

    <div class="bg-white rounded-2xl shadow p-6">
      <h2 class="font-bold mb-4">Notes</h2>
      <form method="post" class="flex gap-2 mb-4">
        <?= adm_csrf_field() ?><input type="hidden" name="action" value="note"><input type="hidden" name="lead_id" value="<?= $id ?>">
        <input name="body" required placeholder="Add a note..." class="flex-1 border rounded-lg px-3 py-2 text-sm">
        <button class="bg-stone-900 text-white px-4 rounded-lg text-sm">Add</button>
      </form>
      <?php foreach ($notes as $n): ?>
        <div class="border-t py-3 text-sm"><span class="text-stone-400"><?= e($n['created_at']) ?> &middot; <?= e($n['author']) ?></span>
          <div class="mt-1"><?= e($n['body']) ?></div></div>
      <?php endforeach; if (!$notes) { echo '<p class="text-sm text-stone-400">No notes yet.</p>'; } ?>
    </div>

    <div class="bg-white rounded-2xl shadow p-6">
      <h2 class="font-bold mb-4">Private portfolio link</h2>
      <?php if ($pfTok):
        $pfUrl  = pf_token_url($pfTok);
        $uses   = (int)$pfTok['uses'];
        $exp    = $pfTok['expires_at'];
        /* Days left, not a bare date: "expires 2027-01-13" needs arithmetic
           from whoever reads it, and the whole point of the panel is to be
           read at a glance. pf_token_valid treats the expiry date as running
           to its own 23:59:59, so the maths matches what the gate does. */
        $left   = $exp ? (int)floor((strtotime($exp . ' 23:59:59') - time()) / 86400) : null;
      ?>
        <div class="text-sm break-all bg-stone-50 border rounded-lg p-3 mb-3"><?= e($pfUrl) ?></div>
        <div class="flex flex-wrap gap-2 text-xs mb-3">
          <span class="px-2 py-1 rounded-full <?= $uses > 0 ? 'bg-emerald-100 text-emerald-800' : 'bg-stone-100 text-stone-600' ?> font-semibold">
            <?= $uses > 0 ? 'Opened &middot; ' . $uses . ' visit' . ($uses === 1 ? '' : 's') : 'Not opened yet' ?>
          </span>
          <span class="px-2 py-1 rounded-full bg-stone-100 text-stone-600">
            <?php if ($left === null): ?>No expiry
            <?php elseif ($left < 0): ?><span class="text-red-600 font-semibold">Expired <?= e($exp) ?></span>
            <?php else: ?><?= $left ?> day<?= $left === 1 ? '' : 's' ?> left &middot; <?= e($exp) ?><?php endif; ?>
          </span>
          <?php if ($pfTok['last_used_at']): ?>
            <span class="px-2 py-1 rounded-full bg-stone-100 text-stone-600">Last opened <?= e($pfTok['last_used_at']) ?></span>
          <?php endif; ?>
          <?php if ((int)$pfTok['lead_id'] !== (int)$id): ?>
            <span class="px-2 py-1 rounded-full bg-amber-100 text-amber-800">Shared with lead #<?= (int)$pfTok['lead_id'] ?> &middot; same email</span>
          <?php endif; ?>
        </div>
        <p class="text-xs text-stone-400">Revoke or re-label it in <a class="underline" href="/admin/portfolio.php">Portfolio</a>.</p>
      <?php else: ?>
        <p class="text-sm text-stone-500">No link for this lead.<?= $pfWhy ? ' <span class="text-stone-400">(' . e($pfWhy) . ')</span>' : '' ?></p>
        <?php if (!pf_auto_link_enabled($db)): ?>
          <p class="text-xs text-amber-700 mt-2">Automatic links are switched off.</p>
        <?php endif; ?>
      <?php endif; ?>
    </div>

    <div class="bg-white rounded-2xl shadow p-6">
      <h2 class="font-bold mb-4">Email history</h2>
      <?php foreach ($emails as $m): ?>
        <div class="border-t py-2 text-sm flex justify-between gap-3">
          <span class="truncate"><?= e($m['subject']) ?> <span class="text-stone-400">&rarr; <?= e($m['recipient']) ?></span></span>
          <span class="<?= $m['status'] === 'sent' ? 'text-emerald-700' : 'text-red-600' ?> font-semibold"><?= e($m['status']) ?></span>
        </div>
        <?php if ($m['error']): ?><div class="text-xs text-red-500 pb-1"><?= e($m['error']) ?></div><?php endif; ?>
      <?php endforeach; if (!$emails) { echo '<p class="text-sm text-stone-400">No emails logged.</p>'; } ?>
      <?php $anyFailed = false; foreach ($emails as $m) { if ($m['status'] !== 'sent') { $anyFailed = true; break; } } ?>
      <form method="post" class="border-t pt-3 mt-1">
        <?= adm_csrf_field() ?>
        <input type="hidden" name="action" value="resend_notify">
        <input type="hidden" name="lead_id" value="<?= $id ?>">
        <button class="text-sm px-3 py-2 rounded-lg <?= $anyFailed ? 'bg-emerald-700 text-white' : 'bg-stone-100 text-stone-700' ?>">
          Resend notification
        </button>
        <span class="text-xs text-stone-400 ml-2">
          <?= $anyFailed ? 'A previous send failed - retry it now.' : 'Sends the lead details to your inbox again.' ?>
          Takes a few seconds.</span><span class="text-xs text-stone-400">
        </span>
      </form>
    </div>
  </div>

  <div class="space-y-6">
    <form method="post" class="bg-white rounded-2xl shadow p-6 space-y-4 text-sm">
      <?= adm_csrf_field() ?><input type="hidden" name="action" value="update"><input type="hidden" name="lead_id" value="<?= $id ?>">
      <h2 class="font-bold">Manage</h2>
      <label class="block font-semibold">Status
        <select name="status" class="mt-1 w-full border rounded-lg px-2 py-2">
          <?php foreach (ADM_STATUSES as $s2): ?><option <?= $L['status'] === $s2 ? 'selected' : '' ?>><?= $s2 ?></option><?php endforeach; ?>
        </select></label>
      <label class="block font-semibold">Next follow-up
        <input type="date" name="next_follow_up" value="<?= e($L['next_follow_up']) ?>" class="mt-1 w-full border rounded-lg px-2 py-2"></label>
      <label class="block font-semibold">Order value (USD)
        <input name="order_value" inputmode="decimal"
               value="<?= $L['order_value'] === null ? '' : e(rtrim(rtrim(number_format((float)$L['order_value'], 2, '.', ''), '0'), '.')) ?>"
               placeholder="e.g. 4500 &mdash; leave blank if not known"
               class="mt-1 w-full border rounded-lg px-2 py-2">
        <span class="text-xs font-normal text-stone-500">Set this when a deal is won. Blank is recorded as unknown, not zero.</span></label>
      <label class="block font-semibold">Assigned to
        <input name="assigned_to" value="<?= e($L['assigned_to']) ?>" placeholder="TODO(fabrioza): team member" class="mt-1 w-full border rounded-lg px-2 py-2"></label>
      <button class="w-full bg-emerald-700 text-white font-bold rounded-lg py-2.5 hover:bg-emerald-800">Save</button>
    </form>

    <form method="post" class="bg-white rounded-2xl shadow p-6"
          onsubmit="return confirm('Permanently delete this lead and all its notes? This is the GDPR erasure action and cannot be undone.')">
      <?= adm_csrf_field() ?><input type="hidden" name="action" value="delete"><input type="hidden" name="lead_id" value="<?= $id ?>">
      <h2 class="font-bold mb-2 text-red-700">Danger zone</h2>
      <p class="text-xs text-stone-500 mb-3">Hard-deletes the lead + notes (right to erasure). Logged to the audit trail without PII.</p>
      <button class="w-full border border-red-300 text-red-700 font-bold rounded-lg py-2 hover:bg-red-50">Delete lead</button>
    </form>
  </div>
</div>
<?php adm_foot();
