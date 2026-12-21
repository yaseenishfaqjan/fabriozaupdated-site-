<?php
/**
 * FABRIOZA outreach - opt-out, tokens and copy helpers.
 *
 * WHY THIS EXISTS: the follow-up sequence had no opt-out of any kind. A lead
 * could only stop mail by replying in words, which nobody parses. One-click
 * unsubscribe is both the legal expectation and the thing that keeps a domain
 * out of spam folders: a recipient who cannot opt out presses "junk" instead,
 * and that is what actually costs deliverability.
 */

require_once __DIR__ . '/db.php';

/* ---------- schema ------------------------------------------------------ */

/**
 * Idempotent. ALTER TABLE ADD COLUMN throws if the column exists, and SQLite
 * has no IF NOT EXISTS for it, so each is wrapped exactly as db.php does for
 * sequences_paused - a bare exec() would abort the whole request.
 */
function ob_migrate(PDO $db): void {
    foreach ([
        'unsubscribed     INTEGER DEFAULT 0',
        'unsubscribed_at  TEXT',
        'unsub_token      TEXT',
        'outreach_sent_at TEXT',
        'bounced          INTEGER DEFAULT 0',
    ] as $col) {
        try { $db->exec('ALTER TABLE leads ADD COLUMN ' . $col); }
        catch (PDOException $e) { /* already there */ }
    }
    try { $db->exec('CREATE UNIQUE INDEX IF NOT EXISTS leads_unsub_token ON leads(unsub_token)'); }
    catch (PDOException $e) { }
}

/* ---------- opt-out ----------------------------------------------------- */

/** Get-or-create this lead's permanent unsubscribe token. */
function ob_unsub_token(PDO $db, int $leadId): string {
    $cur = $db->prepare('SELECT unsub_token FROM leads WHERE id = ?');
    $cur->execute([$leadId]);
    $t = (string)($cur->fetchColumn() ?: '');
    if ($t !== '') return $t;

    // url-safe, no padding: it travels in a query string and in a header
    $t = rtrim(strtr(base64_encode(random_bytes(18)), '+/', '-_'), '=');
    $db->prepare('UPDATE leads SET unsub_token = ? WHERE id = ?')->execute([$t, $leadId]);
    return $t;
}

function ob_unsub_url(string $token): string {
    return 'https://fabrioza.com/unsubscribe?t=' . rawurlencode($token);
}

/**
 * The gate. Checked immediately before EVERY send, never cached and never
 * read from a list built earlier in the run: a person who opts out while a
 * batch is still going must not receive the rest of that batch.
 */
function ob_may_email(PDO $db, int $leadId): array {
    $st = $db->prepare('SELECT email, unsubscribed, bounced FROM leads WHERE id = ?');
    $st->execute([$leadId]);
    $r = $st->fetch(PDO::FETCH_ASSOC);
    if (!$r)                                            return [false, 'lead not found'];
    if (!filter_var($r['email'] ?? '', FILTER_VALIDATE_EMAIL)) return [false, 'no valid email'];
    if (!empty($r['unsubscribed']))                     return [false, 'unsubscribed'];
    if (!empty($r['bounced']))                          return [false, 'hard bounced'];
    return [true, ''];
}

/** Returns the lead id, or 0 if the token is unknown. */
function ob_unsubscribe(PDO $db, string $token): int {
    $st = $db->prepare('SELECT id FROM leads WHERE unsub_token = ?');
    $st->execute([$token]);
    $id = (int)($st->fetchColumn() ?: 0);
    if (!$id) return 0;
    $db->prepare("UPDATE leads
                     SET unsubscribed = 1,
                         unsubscribed_at = COALESCE(unsubscribed_at, datetime('now')),
                         sequences_paused = 1
                   WHERE id = ?")->execute([$id]);
    try {
        $db->prepare('INSERT INTO notes (lead_id, author, body) VALUES (?,?,?)')
           ->execute([$id, 'unsubscribe', 'Unsubscribed via the one-click link.']);
    } catch (PDOException $e) { }
    return $id;
}

/* ---------- copy -------------------------------------------------------- */

/**
 * GBP for the UK, EUR for the EU/EEA, USD for everyone else.
 * The NUMBER is deliberately not converted - 3,000 is the threshold in
 * whichever currency the quote is written in, and inventing an exchange rate
 * to print "£2,370" would be a worse kind of wrong than a round figure.
 */
/**
 * Which currency we QUOTE this customer in.
 *
 * THE RULE IS THE CURRENCY'S VALUE, NOT THE CUSTOMER'S REGION. We quote in a
 * customer's own currency only where one unit of it is worth about a dollar
 * or more - sterling, the euro, and the Gulf dinars. Everyone else is quoted
 * in dollars, the Gulf included: a Saudi riyal is a quarter of a dollar and a
 * Dirham about the same, so "SAR 11,250" is the same money as "$3,000" while
 * reading as three times the price. Owner's rule, 22 Dec 2026.
 *
 * Returns a currency CODE. The sample-credit threshold is always written in
 * US dollars whatever this returns - see the template - because converting it
 * would need a live rate, and a figure that drifts with the market is worse
 * in a quote than one that is plainly labelled.
 */
function ob_currency(?string $country, ?string $email = null): string {
    $c = trim((string)$country);

    // currencies worth at least roughly a dollar
    $GBP = ['United Kingdom','UK','U.K.','Great Britain','England','Scotland','Wales',
            'Northern Ireland','London','Gibraltar'];
    $EUR = ['Austria','Belgium','Bulgaria','Croatia','Cyprus','Czechia','Czech Republic',
            'Denmark','Estonia','Finland','France','Germany','Greece','Hungary','Iceland',
            'Ireland','Italy','Latvia','Liechtenstein','Lithuania','Luxembourg','Malta',
            'Monaco','Netherlands','Norway','Poland','Portugal','Romania','Slovakia',
            'Slovenia','Spain','Sweden','Switzerland'];
    $DINAR = ['Kuwait' => 'KWD', 'Bahrain' => 'BHD', 'Oman' => 'OMR', 'Jordan' => 'JOD'];

    if ($c !== '') {
        if (in_array($c, $GBP, true))  return 'GBP';
        if (in_array($c, $EUR, true))  return 'EUR';
        if (isset($DINAR[$c]))         return $DINAR[$c];
        return 'USD';                  // USA, Saudi, UAE, Qatar, Pakistan, India, everywhere else
    }

    /* No country stored - the form did not ask for one until 17 Dec, so most
       leads have none. A domain is a weaker signal than a human's answer and
       is only read when there is no answer at all. */
    if ($email && strpos($email, '@') !== false) {
        $host = strtolower(substr(strrchr($email, '@'), 1));
        if (preg_match('/\.(co\.uk|uk)$/', $host)) return 'GBP';
        if (preg_match('/\.(de|fr|nl|it|es|be|ie|pt|at|fi|gr|sk|si|lv|lt|lu|ee|cy|mt|eu|ch)$/', $host)) return 'EUR';
        if (preg_match('/\.kw$/', $host)) return 'KWD';
        if (preg_match('/\.bh$/', $host)) return 'BHD';
    }
    return 'USD';
}

/** "in pounds" / "in euros" / "in Kuwaiti dinar" - or '' when we quote in USD. */
function ob_quote_currency_phrase(string $code): string {
    switch ($code) {
        case 'GBP': return 'pounds';
        case 'EUR': return 'euros';
        case 'KWD': return 'Kuwaiti dinar';
        case 'BHD': return 'Bahraini dinar';
        case 'OMR': return 'Omani rial';
        case 'JOD': return 'Jordanian dinar';
        default:    return '';
    }
}

function ob_what_they_asked(?string $product, ?string $quantity): string {
    $p = trim((string)$product);
    $q = trim((string)$quantity);
    if ($p === '' || strcasecmp($p, 'other') === 0) return 'custom clothing';
    $s = strtolower($p);
    if ($q !== '') {
        $s .= preg_match('/piece|pcs|unit/i', $q) ? ", $q" : ", $q pieces";
    }
    return $s;
}
