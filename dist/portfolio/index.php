<?php
/**
 * FABRIOZA private portfolio - access gate and gallery.
 *
 * Two ways in:
 *   1. the shared password, entered with contact details (every visitor
 *      becomes a CRM lead of form type "Portfolio Access");
 *   2. a personal link, /portfolio?key=TOKEN, which skips the password but
 *      still asks who is opening it, so the lead is still captured.
 *
 * The page is noindex + nofollow and excluded from robots.txt and the
 * sitemap. Media is never a direct file: see api/portfolio-media.php.
 */

require_once __DIR__ . '/../api/portfolio_lib.php';
require_once __DIR__ . '/../api/mailer.php';

header('X-Robots-Tag: noindex, nofollow, noarchive');
header('Referrer-Policy: strict-origin-when-cross-origin');

$db = crm_db();
pf_migrate($db);
pf_session_start();

$err = '';
/* POST-REDIRECT-GET ON FAILURE AS WELL AS SUCCESS.

   A successful sign-in already redirected. A FAILED one did not: it fell
   through and rendered the page straight out of the POST response, which
   leaves a POST in the browser's history. Reload that entry, or press Back to
   it, and Chrome refuses to re-display it and offers "Confirm Form
   Resubmission" / ERR_CACHE_MISS instead - on a page whose whole job is to let
   a buyer in. One mistyped password was enough to put them there.

   The message and the typed fields are carried in the session across one
   redirect. The PASSWORD IS NEVER CARRIED: it would then sit in the session
   store, and the point of a failed attempt is that it should be retyped. */
$err  = (string)($_SESSION['pf_err'] ?? '');
$old  = (array)($_SESSION['pf_old'] ?? []);
unset($_SESSION['pf_err'], $_SESSION['pf_old']);
$token = null;
$tokenKey = trim((string)($_GET['key'] ?? ''));
if ($tokenKey !== '') { $token = pf_token_valid($db, $tokenKey); }

/* ---------- CSRF ------------------------------------------------------- */
if (empty($_SESSION['pf_csrf'])) { $_SESSION['pf_csrf'] = bin2hex(random_bytes(32)); }
$csrf = $_SESSION['pf_csrf'];

/* ---------- submit ----------------------------------------------------- */
if ($_SERVER['REQUEST_METHOD'] === 'POST' && !pf_signed_in($db)) {
    $ipHash = crm_ip_hash();

    if (!hash_equals($csrf, (string)($_POST['csrf'] ?? ''))) {
        $err = 'Your session expired. Please try again.';
    }
    // Honeypot: a real person never fills this in; it is off-screen and
    // aria-hidden. Answer exactly like a wrong password so a bot learns
    // nothing from the difference.
    elseif (trim((string)($_POST['website'] ?? '')) !== '') {
        $err = 'That password is not correct.';
    }
    // PREFIXED key: the rate_limits table is shared with the public forms and
    // keyed on ip_hash alone. Without the prefix, five wrong passwords here
    // would also lock this visitor out of the quote form.
    elseif (!crm_rate_limit_ok($db, 'pf:' . $ipHash, 5, 900)) {
        $err = 'Too many attempts. Please try again in 15 minutes.';
    } else {
        $name    = trim((string)($_POST['name'] ?? ''));
        $email   = trim((string)($_POST['email'] ?? ''));
        $company = trim((string)($_POST['company'] ?? ''));
        $country = trim((string)($_POST['country'] ?? ''));
        $wa      = trim((string)($_POST['whatsapp'] ?? ''));
        $pass    = (string)($_POST['password'] ?? '');

        if ($name === '' || $email === '' || $country === '') {
            $err = 'Please complete the required fields.';
        } elseif (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
            $err = 'Please enter a valid email address.';
        } elseif (!$token && !pf_password_ok($db, $pass)) {
            $err = 'That password is not correct.';
        } else {
            $ua  = substr((string)($_SERVER['HTTP_USER_AGENT'] ?? ''), 0, 300);
            // Cloudflare supplies the IP country for free and it cannot be
            // spoofed by the visitor, unlike a self-declared dropdown.
            $ipc = substr((string)($_SERVER['HTTP_CF_IPCOUNTRY'] ?? ''), 0, 4);

            $formType   = 'Portfolio Access';
            $sourcePage = '/portfolio' . ($token ? '?key=' . substr($tokenKey, 0, 6) . '...' : '');
            $msgParts   = array_filter([
                $wa  ? 'WhatsApp: ' . $wa : '',
                $ipc ? 'IP country: ' . $ipc : '',
                $token ? 'Opened a personal link: ' . (string)$token['label'] : '',
                'User agent: ' . $ua,
            ]);
            $message = implode("\n", $msgParts);

            $leadId = null;
            try {
                $score = crm_lead_score([
                    'quantity' => '', 'company' => $company,
                    'form_type' => $formType, 'utm_medium' => '',
                ]);
                $st = $db->prepare('INSERT INTO leads
                    (name,email,company,country,product_type,quantity,message,form_type,
                     source_page,lead_score,gdpr_consent,gdpr_consent_ts,ip_hash)
                    VALUES (?,?,?,?,?,?,?,?,?,?,1,CURRENT_TIMESTAMP,?)');
                $st->execute([$name, $email, $company, $country, '', '',
                              $message, $formType, $sourcePage, $score, $ipHash]);
                $leadId = (int)$db->lastInsertId();
            } catch (Throwable $e) {
                // Never block access on a CRM write. The visitor was given a
                // password; losing the lead row is our problem, not theirs.
                crm_file_log('portfolio lead insert failed: ' . $e->getMessage());
            }

            $visitorId = pf_visitor_upsert($db, [
                'lead_id' => $leadId, 'name' => $name, 'email' => $email,
                'company' => $company, 'country' => $country, 'ip_country' => $ipc,
                'whatsapp' => $wa, 'user_agent' => $ua, 'ip_hash' => $ipHash,
                'token_id' => $token ? (int)$token['id'] : null,
            ]);
            if ($token) { pf_token_used($db, (int)$token['id']); }
            pf_log($db, $visitorId, 'access', $token ? 'personal link' : 'password');

            $_SESSION['pf_visitor'] = $visitorId;
            $_SESSION['pf_name']    = $name;

            // Same notification path and subject format as every other form.
            try {
                $subject = "New Lead" . ($leadId ? " #$leadId" : "") . ": $formType - $name";
                $html = buildNotificationEmail($leadId, $formType, $name, $email,
                    $company, $country, '', '', $message, 'Portfolio', $sourcePage);
                foreach (fab_mail_to() as $to) { fab_send($to, '', $subject, $html, $email, $name); }
                crm_notify("\xF0\x9F\x9F\xA2 NEW LEAD #$leadId ($formType)\n$country");
            } catch (Throwable $e) {
                crm_file_log('portfolio notify failed: ' . $e->getMessage());
            }

            header('Location: /portfolio');
            exit;
        }
    }
}

/* Set inside the POST branch above; anything reaching here with $err set came
   from a POST, so bounce it to a GET carrying the message. The ?key= is kept,
   or one typo would drop a personal-link visitor onto the password form. */
if ($_SERVER['REQUEST_METHOD'] === 'POST' && $err !== '') {
    $_SESSION['pf_err'] = $err;
    $_SESSION['pf_old'] = [
        'name'     => (string)($_POST['name'] ?? ''),
        'email'    => (string)($_POST['email'] ?? ''),
        'company'  => (string)($_POST['company'] ?? ''),
        'country'  => (string)($_POST['country'] ?? ''),
        'whatsapp' => (string)($_POST['whatsapp'] ?? ''),
    ];
    header('Location: /portfolio' . ($tokenKey !== '' ? '?key=' . rawurlencode($tokenKey) : ''));
    exit;
}

$signedIn = pf_signed_in($db);
$visitorName = (string)($_SESSION['pf_name'] ?? '');
$countries = require __DIR__ . '/_countries.php';
// Categories are resolved only for a signed-in visitor: building signed URLs
// for someone sitting at the gate would mint credentials nobody may use.
$categories = $signedIn ? pf_categories($db) : [];
$hasMedia   = $categories !== [];
include __DIR__ . '/_view.php';
