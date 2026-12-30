<?php
/**
 * FABRIOZA CRM follow-up sequence processor (CLI only, run daily via cron):
 *   30 6 * * * docker exec fabrioza-web php /var/www/html/api/process-sequences.php
 *
 * For each sequence rule: find leads of that form_type whose lead age has
 * reached the rule's day offset, that are still in an "open" status, not
 * paused, and that have not already received this template (checked against
 * email_log with a [seq:*] subject tag). Sends + logs.
 *
 * Also applies the status auto-progression rules:
 *   - quoted for 14+ days with no follow-up date -> next_follow_up = today
 */
if (PHP_SAPI !== 'cli') { http_response_code(403); exit('CLI only'); }

use PHPMailer\PHPMailer\PHPMailer;
use PHPMailer\PHPMailer\Exception;
require __DIR__ . '/lib/Exception.php';
require __DIR__ . '/lib/PHPMailer.php';
require __DIR__ . '/lib/SMTP.php';
require __DIR__ . '/db.php';
// AFTER the lib requires above, never before: mailer.php pulls the same
// PHPMailer files with require_once, and a plain require of them later
// would fatal on "cannot redeclare".
require_once __DIR__ . '/mailer.php';   // fab_send(): Resend first, SMTP fallback
require_once __DIR__ . '/portfolio_lib.php'; // the lead's private portfolio link


/* Sequence config: form_type => list of [day_offset, template, only_status] */
$SEQUENCES = [
    'Quote'         => [[3, 'quote-day3', 'new']],
    'Contact Form'  => [[3, 'quote-day3', 'new']],
    'Trial Order'   => [[2, 'trial-day2', 'new']],
    'Guide Download'            => [[5, 'guide-day5', 'new']],
    'Free Guide Download'       => [[5, 'guide-day5', 'new']],
    'Free Pricing Guide Download' => [[5, 'guide-day5', 'new']],
];

$db = crm_db();
$host = getenv('SMTP_HOST') ?: 's99.veladns.com';
$port = (int)(getenv('SMTP_PORT') ?: 587);
$user = getenv('SMTP_USER') ?: '';
$pass = getenv('SMTP_PASS') ?: '';
$dry  = in_array('--dry-run', $argv ?? [], true);

// Was its own SMTP-only PHPMailer, which is why every sequence send failed
// with "Could not connect to SMTP host" while the auto-reply went out fine
// over Resend. Delegates to fab_send now - Resend first, SMTP fallback -
// exactly like send-email.php. The signature is unchanged so the call site
// below does not move; $host/$port/$user/$pass are ignored because fab_send
// reads the same environment itself.
function seqMail($host, $port, $user, $pass, $to, $toName, $subject, $body): array {
    $replyTo = getenv('MAIL_TO') ? explode(',', getenv('MAIL_TO'))[0] : ($user ?: '');
    [$ok, $note] = fab_send($to, $toName, $subject, $body, $replyTo, 'FABRIOZA');
    return [$ok, $ok ? '' : $note];
}

$sent = $skipped = 0;
foreach ($SEQUENCES as $formType => $rules) {
    foreach ($rules as [$days, $tpl, $onlyStatus]) {
        $tag = "[seq:$tpl]";
        $st = $db->prepare(
            "SELECT * FROM leads
             WHERE form_type = ? AND status = ? AND sequences_paused = 0
               AND created_at <= datetime('now', ?)
               AND created_at >  datetime('now', ?)      -- don't mail ancient leads on first rollout
               -- NOTE: this deliberately matches the log row whatever its
               -- status, so a FAILED attempt also blocks a retry. That looks
               -- like a bug and is not one. The mail host banned this server
               -- from 8 Sep to 22 Oct 2026; the sequence ran every morning
               -- through it and logged ~70 failures. Tightening this to
               -- status = 'sent' would unblock all of them at once and fire
               -- a day-3 nudge at people
               -- whose enquiry is a month old and who are getting a personal
               -- reply instead. Leave it.
               AND id NOT IN (SELECT lead_id FROM email_log WHERE lead_id IS NOT NULL AND subject LIKE ?)");
        $st->execute([$formType, $onlyStatus, "-$days days", '-' . ($days + 14) . ' days', "$tag%"]);
        foreach ($st->fetchAll() as $lead) {
            $make = require __DIR__ . "/email-templates/$tpl.php";
            $mail = $make($lead);

            /* ONE line with the portfolio link, and ONLY for a lead who has
               not opened it yet. Somebody who already looked does not need
               telling again, and a follow-up that repeats what you have
               already done reads as automated - which is the one thing a
               follow-up must not read as.
               The link is the SAME one the thank-you email carried: a second,
               different "personal" link is how a real buyer decides the first
               was a phishing attempt. */
            try {
                if (pf_auto_link_enabled($db)
                    && !pf_lead_opened($db, (int)$lead['id'], (string)$lead['email'])) {
                    $tok = pf_token_for_lead($db, (int)$lead['id'], $lead);
                    if ($tok) {
                        $sig  = '<p>Best regards,<br><strong>The FABRIOZA Team</strong></p>';
                        $line = pf_link_block_html(pf_token_url($tok), true);
                        /* Inserted before the signature, not appended after it:
                           the wrapper puts the address block and the unsubscribe
                           line below that, and a link under those reads as
                           footer furniture nobody clicks. */
                        if (strpos($mail['body'], $sig) !== false) {
                            $mail['body'] = str_replace($sig, $line . $sig, $mail['body']);
                        } else {
                            $mail['body'] .= $line;   // wrapper changed; still send it
                        }
                    }
                }
            } catch (Throwable $e) {
                error_log('sequence portfolio line skipped for lead ' . $lead['id'] . ': ' . $e->getMessage());
            }
            $subject = $tag . ' ' . $mail['subject'];
            if ($dry) { echo "DRY: would send $tpl to lead #{$lead['id']} <{$lead['email']}>\n"; continue; }
            if ($pass === '') { fwrite(STDERR, "SMTP not configured\n"); exit(1); }
            [$ok, $err] = seqMail($host, $port, $user, $pass, $lead['email'], $lead['name'], $mail['subject'], $mail['body']);
            $db->prepare('INSERT INTO email_log (lead_id, recipient, subject, status, error) VALUES (?,?,?,?,?)')
               ->execute([$lead['id'], $lead['email'], mb_substr($subject, 0, 200), $ok ? 'sent' : 'failed', mb_substr($err, 0, 500)]);
            echo ($ok ? 'sent' : 'FAILED') . ": $tpl -> lead #{$lead['id']} <{$lead['email']}>\n";
            $ok ? $sent++ : $skipped++;
        }
    }
}

/* Auto-progression: quoted 14+ days -> surface in the follow-up queue today */
$n = $db->exec("UPDATE leads SET next_follow_up = date('now')
    WHERE status = 'quoted' AND next_follow_up IS NULL
      AND created_at <= datetime('now','-14 days')");
echo "sequences: $sent sent, $skipped failed | stale-quoted surfaced: $n\n";
