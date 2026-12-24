<?php
/**
 * FABRIOZA portfolio outreach.
 *
 *   php outreach_send.php --limit=30 [--send] [--group=apology|normal|all]
 *
 * DRY RUN unless --send is passed. Prints exactly what it would do.
 *
 * Rules this enforces, each learned from something that went wrong here:
 *
 *  - CONSENT IS CHECKED, NOT ASSUMED. Only gdpr_consent=1 is ever eligible.
 *    65 of the 158 unworked leads never consented and are untouchable.
 *  - THE OPT-OUT GATE IS RE-READ BEFORE EVERY SINGLE SEND, never from the
 *    list built at the start: somebody who unsubscribes during a 45-minute
 *    batch must not receive the rest of it.
 *  - A FAILURE NEVER PAUSES ANYBODY. The run stops instead, so a broken
 *    mail path cannot silently burn through the list.
 *  - ANYONE MID-CONVERSATION IS SKIPPED. A real inbox reply means a human is
 *    already talking to them; a bulk mail would read as nobody listening.
 */

require_once '/var/www/html/api/outreach_lib.php';
require_once '/var/www/html/api/mailer.php';
require_once '/var/www/html/api/portfolio_lib.php';

$opt    = getopt('', ['limit::', 'send', 'group::', 'min-gap::', 'max-gap::']);
$LIMIT  = max(1, (int)($opt['limit'] ?? 30));
$LIVE   = isset($opt['send']);
$GROUP  = $opt['group'] ?? 'all';
$MINGAP = max(1, (int)($opt['min-gap'] ?? 60));
$MAXGAP = max($MINGAP, (int)($opt['max-gap'] ?? 90));

$db = crm_db();
ob_migrate($db);
pf_migrate($db);

/* ---------- who is eligible, and in what order -------------------------- */

$rows = $db->query("
  SELECT l.id, l.name, l.email, l.company, l.country, l.product_type, l.quantity,
         l.created_at, l.lead_score,
         (SELECT COUNT(*) FROM email_log e WHERE e.lead_id = l.id) mail_tried,
         (SELECT COUNT(*) FROM email_log e WHERE e.lead_id = l.id AND e.status = 'sent') mail_ok,
         (SELECT COUNT(*) FROM notes n WHERE n.lead_id = l.id AND n.author = 'inbox-import') replied
    FROM leads l
   WHERE (l.status IN ('new','') OR l.status IS NULL)
     AND l.gdpr_consent = 1
     AND COALESCE(l.unsubscribed,0) = 0
     AND COALESCE(l.bounced,0) = 0
     AND l.outreach_sent_at IS NULL
     /* A PORTFOLIO SIGN-IN IS NOT A PROSPECT TO INVITE. Signing in creates a
        lead row of its own, so these people already hold a working link and
        most have already browsed. An email telling them we have put our
        portfolio online, with their link, reads as if nobody here is paying
        attention. */
     AND COALESCE(l.form_type,'') <> 'Portfolio Access'
     /* THE SAME ADDRESS MUST NOT BE EMAILED IN A LATER BATCH. The in-run
        dedupe below only sees one run; outreach_sent_at is per LEAD, and two
        leads can share an address. Two people were about to get a second copy
        on a different day. */
     AND NOT EXISTS (SELECT 1 FROM leads l2
                      WHERE lower(l2.email) = lower(l.email)
                        AND l2.outreach_sent_at IS NOT NULL)
     /* ALREADY BROWSED THE PORTFOLIO. Seven people have signed in and looked
        through it, some after sending a full spec. This email's whole premise
        is that they can now see our work for themselves - saying that to
        somebody who read the gallery two days ago tells them nobody here is
        paying attention. They need a personal reply, not this. Matched on ADDRESS,
        not lead id: a sign-in creates its own row, so the enquiry row and the
        visit row are different leads for the same human. */
     AND NOT EXISTS (SELECT 1 FROM portfolio_visitors pv
                      WHERE lower(pv.email) = lower(l.email))
   ORDER BY l.id DESC")->fetchAll(PDO::FETCH_ASSOC);

/**
 * OUR OWN ADDRESSES AND TEST ROWS. The dry run put info@fabrioza.com in the
 * queue three times - the business would have emailed itself, from itself,
 * and every reply would have landed in the same inbox as the enquiry.
 */
$OWN = ['info@fabrioza.com', 'fabriozadotcom@gmail.com', 'yasinishfaqllc5@gmail.com',
        'yaseenchoudhary898@gmail.com'];

/* Rows that are our own testing, by what somebody typed into the form rather
   than by address: "Deploy Test", "tets", and anything naming this business or
   the owner's other project. */
$TEST_WORDS = '/\b(test|tets)\b|fabrioza|storehouse/i';

/* ADDRESSES THE PROVIDER WILL NOT DELIVER TO. Resend keeps a suppression list
   (a previous hard bounce or a spam complaint) and silently refuses anything
   addressed to one - our log still records "sent", because the API accepted it.
   Fetched live rather than hard-coded, since it grows on its own. Fails OPEN:
   if the fetch breaks, the run continues, because sending to a suppressed
   address is refused by Resend anyway and costs nothing. */
$SUPPRESSED = [];
$rkey = getenv('RESEND_API_KEY');
if ($rkey) {
    $ch = curl_init('https://api.resend.com/suppressions');
    curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 20,
        CURLOPT_HTTPHEADER => ['Authorization: Bearer ' . $rkey]]);
    $raw = curl_exec($ch);
    if (curl_getinfo($ch, CURLINFO_HTTP_CODE) === 200) {
        foreach ((json_decode((string)$raw, true)['data'] ?? []) as $x)
            if (!empty($x['email'])) $SUPPRESSED[strtolower((string)$x['email'])] = true;
        fwrite(STDERR, sprintf("  provider suppression list: %d address(es)\n", count($SUPPRESSED)));
    } else {
        fwrite(STDERR, "  WARNING: could not read the suppression list; continuing without it\n");
    }
}

$queue = [];
$seen  = [];          // one email address, one message
foreach ($rows as $r) {
    if ((int)$r['replied'] > 0) continue;                       // human already on it
    if (!filter_var($r['email'], FILTER_VALIDATE_EMAIL)) continue;
    $key = strtolower(trim($r['email']));
    if (in_array($key, $OWN, true)) continue;
    if (isset($SUPPRESSED[$key])) continue;                     // provider refuses it
    if (preg_match($TEST_WORDS, (string)$r['name'] . ' ' . (string)$r['company'])) continue;
    /* DEDUPE BY ADDRESS, NOT BY LEAD. The same person can fill the form more
       than once - one address had THREE rows - and three identical emails in
       one afternoon is how a warm lead decides you are a spammer. The rows
       stay separate in the CRM; only the sending collapses. Rows arrive newest
       first, so the first one seen is the most recent enquiry. */
    if (isset($seen[$key])) continue;
    $seen[$key] = true;
    // "apology" = we tried to reach them and every attempt failed
    $r['group'] = ((int)$r['mail_tried'] > 0 && (int)$r['mail_ok'] === 0) ? 'apology' : 'normal';
    if ($GROUP !== 'all' && $r['group'] !== $GROUP) continue;
    $queue[] = $r;
}
// apology first - they asked and heard nothing, which is the debt we owe
usort($queue, function ($a, $b) {
    if ($a['group'] !== $b['group']) return $a['group'] === 'apology' ? -1 : 1;
    return (int)$b['lead_score'] <=> (int)$a['lead_score'];
});
$queue = array_slice($queue, 0, $LIMIT);

/* ---------- the message ------------------------------------------------- */

/**
 * THE PRODUCT STRING AS A BUYER WOULD READ IT.
 * "Custom clothing (UK)" is OUR form's name for a region selector; no customer
 * ever typed it, and "your custom clothing (uk) enquiry" reads as a database
 * field leaking into a sentence.
 */
function ob_pretty_product(?string $p): string {
    $p = trim((string)$p);
    return (string)preg_replace('/\s*\((uk|usa|us|eu|au|ca)\)\s*$/i', '', $p);
}

/**
 * WHAT THEY ASKED, FOR PROSE. Quantity is included only when it is SHORT.
 * One real row's quantity is "50 piece per garment style, (5) styles total" -
 * a whole sentence. Pasted into a subject line it produced 110 characters,
 * which every mail client truncates mid-word.
 */
function ob_asked_prose(array $L): string {
    $p = ob_pretty_product($L['product_type'] ?? '');
    if ($p === '' || strcasecmp($p, 'other') === 0) return '';
    $out = strtolower($p);
    $q = trim((string)($L['quantity'] ?? ''));
    if ($q !== '' && mb_strlen($q) <= 22)
        $out .= preg_match('/piece|pcs|unit/i', $q) ? ", $q" : ", $q pieces";
    return $out;
}

function ob_email_html(array $L, string $link, string $unsub, string $curPhrase): string {
    $name  = trim((string)$L['name']);
    $first = $name !== '' ? explode(' ', $name)[0] : 'there';
    $asked = ob_asked_prose($L);
    $e     = fn($s) => htmlspecialchars((string)$s, ENT_QUOTES, 'UTF-8');

    /* THE OPENING NAMES WHAT THEY ASKED FOR, when we know it. A generic
       "the clothing project you mentioned", sent to somebody who wrote
       "t-shirts, 100-250 pieces", reads as a mail-merge; their own words
       read as a reply. */
    $open = $asked !== ''
      ? "I hope you're well. You asked us about <strong>" . $e($asked) . '</strong>, and I '
      . 'wanted to share a couple of things that may help.'
      : "I hope you're well. I wanted to share a couple of things that may help with the "
      . 'clothing project you mentioned to us.';

    $sorry = $L['group'] === 'apology'
      ? '<p style="margin:0 0 16px">I am sorry we never came back to you at the time. Our email '
      . 'system was failing and our replies never left the building - that was our fault, not yours.</p>'
      : '';

    $li = 'margin:0 0 14px;padding-left:2px';

    return '<!doctype html><html><body style="margin:0;padding:0;background:#f7f7f5">'
      . '<div style="max-width:560px;margin:0 auto;padding:28px 22px;'
      . 'font-family:ui-sans-serif,system-ui,-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;'
      . 'font-size:15px;line-height:1.62;color:#1a1a1a">'

      . '<p style="margin:0 0 18px">Hello ' . $e($first) . ',</p>'
      . '<p style="margin:0 0 16px">' . $open . '</p>'
      . $sorry

      . '<p style="margin:0 0 14px">You can now see our work for yourself:</p>'

      . '<ul style="margin:0 0 18px;padding-left:20px">'
      . '<li style="' . $li . '">Our <a href="' . $e($link) . '" style="color:#4A7C59;font-weight:600">'
      . 'factory portfolio</a>, with real production photos of the cutting, sewing, printing, '
      . 'embroidery and finishing on recent orders.</li>'
      . '<li style="' . $li . '">Our <a href="https://fabrioza.com/fabric-library" '
      . 'style="color:#4A7C59;font-weight:600">fabric library</a>, with the fabrics we work with '
      . 'every day, photographed on the table, from lightweight mesh up to 400 GSM heavyweight terry.</li>'
      . '</ul>'

      . '<p style="margin:0 0 20px"><a href="' . $e($link) . '" '
      . 'style="display:inline-block;background:#4A7C59;color:#fff;text-decoration:none;'
      . 'padding:13px 24px;border-radius:8px;font-weight:600">Open the portfolio</a></p>'

      . '<p style="margin:0 0 16px">If you do not see the exact product you have in mind, that is no '
      . 'problem. We custom-make every piece to your own design, fabric and measurements, starting '
      . 'from 20 pieces.</p>'

      . '<p style="margin:0 0 16px">Whenever you are ready, just reply with your design, artwork or '
      . 'idea, the quantity and the sizes, and I will come back the same day with pricing and a sample '
      . 'timeline. Samples are ready within 7 days, and the sample cost is credited against your bulk '
      . 'order: in full on orders of US$3,000 or more, and 40% on smaller orders.'
      . ($curPhrase !== '' ? ' We quote in ' . $e($curPhrase) . ' for customers like you.' : '')
      . '</p>'

      . '<p style="margin:0 0 18px">If you have already found a supplier, or your plans have changed, '
      . 'just reply "no thanks" and I will not write again.</p>'

      . '<p style="margin:0 0 4px">Best regards,</p>'
      . '<p style="margin:0 0 2px"><strong>Yaseen</strong><br>CEO and Founder, FABRIOZA</p>'
      . '<p style="margin:0 0 22px;font-size:14px;color:#5a5a55">'
      . '<a href="mailto:info@fabrioza.com" style="color:#4A7C59">info@fabrioza.com</a> &middot; '
      . '<a href="https://wa.me/923124815601" style="color:#4A7C59">wa.me/923124815601</a></p>'

      . '<p style="margin:0;padding-top:16px;border-top:1px solid #e6e6e2;font-size:12.5px;color:#7a7a74">'
      . 'Would rather not hear from us? Reply "no thanks", or '
      . '<a href="' . $e($unsub) . '" style="color:#7a7a74">unsubscribe here</a>. '
      . 'You are receiving this because you contacted FABRIOZA through our website.</p>'

      . '</div></body></html>';
}

/* ---------- run --------------------------------------------------------- */

printf("%s  %d in the queue  (gap %d-%ds)\n\n",
    $LIVE ? 'SENDING' : 'DRY RUN (nothing is sent)', count($queue), $MINGAP, $MAXGAP);
printf("  %-5s %-9s %-30s %-22s %s\n", 'id', 'group', 'to', 'asked about', 'result');

$sent = $failed = $skipped = 0;
foreach ($queue as $i => $L) {
    $id = (int)$L['id'];

    // re-read the gate, every time, right before the send
    [$may, $why] = ob_may_email($db, $id);
    if (!$may) { $skipped++; printf("  %-5d %-9s %-30s %-22s SKIP (%s)\n", $id, $L['group'], '-', '-', $why); continue; }

    $token = ob_unsub_token($db, $id);
    $unsub = ob_unsub_url($token);
    $curPhrase = ob_quote_currency_phrase(ob_currency($L['country'], $L['email']));
    $asked = ob_what_they_asked($L['product_type'], $L['quantity']);

    // reuse this lead's existing portfolio link, or make one
    $st = $db->prepare("SELECT token FROM portfolio_tokens WHERE label LIKE ? ORDER BY id DESC LIMIT 1");
    $st->execute(['%#' . $id]);
    $pt = (string)($st->fetchColumn() ?: '');
    if ($pt === '') {
        $label = trim(($L['company'] ?: $L['name'] ?: 'Lead') . ' - #' . $id);
        $pt = pf_token_create($db, $label, null);
    }
    $link = 'https://fabrioza.com/portfolio?key=' . $pt;

    /* Product only. The quantity goes in the BODY - see ob_asked_prose(). */
    $pp = ob_pretty_product($L['product_type'] ?? '');
    $subject = ($pp === '' || strcasecmp($pp, 'other') === 0)
        ? 'Your custom clothing project - our factory portfolio and fabric library'
        : 'Your ' . strtolower($pp) . ' enquiry - our factory portfolio and fabric library';
    if (mb_strlen($subject) > 90)
        $subject = 'Your enquiry - our factory portfolio and fabric library';
    $html = ob_email_html($L, $link, $unsub, $curPhrase);

    $headers = [
        'List-Unsubscribe'      => '<' . $unsub . '>, <mailto:info@fabrioza.com?subject=unsubscribe>',
        'List-Unsubscribe-Post' => 'List-Unsubscribe=One-Click',
    ];

    if (!$LIVE) {
        printf("  %-5d %-9s %-30s %-22s would send\n", $id, $L['group'], mb_substr($L['email'],0,30), mb_substr($asked,0,22));
        continue;
    }

    [$ok, $note] = fab_send($L['email'], $L['name'], $subject, $html,
                            'info@fabrioza.com', 'FABRIOZA', true, $headers);

    $db->prepare('INSERT INTO email_log (lead_id, recipient, subject, status, error) VALUES (?,?,?,?,?)')
       ->execute([$id, $L['email'], mb_substr('[outreach] ' . $subject, 0, 200),
                  $ok ? 'sent' : 'failed', mb_substr((string)$note, 0, 500)]);

    if ($ok) {
        $sent++;
        // NOT sequences_paused. A send is not a conversation.
        $db->prepare("UPDATE leads SET outreach_sent_at = datetime('now') WHERE id = ?")->execute([$id]);
        printf("  %-5d %-9s %-30s %-22s sent\n", $id, $L['group'], mb_substr($L['email'],0,30), mb_substr($asked,0,22));
    } else {
        $failed++;
        printf("  %-5d %-9s %-30s %-22s FAILED: %s\n", $id, $L['group'], mb_substr($L['email'],0,30), mb_substr($asked,0,22), $note);
        fwrite(STDERR, "\nSTOPPING: a send failed and the rest of the batch is cancelled.\n");
        break;                               // stop the whole run, as instructed
    }

    if ($i < count($queue) - 1) sleep(random_int($MINGAP, $MAXGAP));
}

printf("\n  sent %d · failed %d · skipped %d · of %d queued\n", $sent, $failed, $skipped, count($queue));
