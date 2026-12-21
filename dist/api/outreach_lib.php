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
function ob_currency(?string $country, ?string $email = null): string {
    $c = trim((string)$country);
    /* The form did not ask for a country until 17 Dec, so most eligible leads
       have none - and a .co.uk address knows its own currency perfectly well.
       The domain is consulted ONLY when the country is BLANK: a country a
       human typed always outranks a guess from a TLD. */
    if ($c === '' && $email && strpos($email, '@') !== false) {
        $host = strtolower(substr(strrchr($email, '@'), 1));
        if (preg_match('/\.(co\.uk|uk)$/', $host)) return '£';
        if (preg_match('/\.(de|fr|nl|it|es|be|ie|pt|at|fi|gr|sk|si|lv|lt|lu|ee|cy|mt|eu)$/', $host)) return '€';
        return '$';
    }
    if ($c === '') return '$';
    if (in_array($c, ['United Kingdom','UK','Great Britain','England','Scotland','Wales','Northern Ireland'], true)) return '£';
    $eu = ['Austria','Belgium','Bulgaria','Croatia','Cyprus','Czechia','Czech Republic','Denmark','Estonia',
           'Finland','France','Germany','Greece','Hungary','Iceland','Ireland','Italy','Latvia','Liechtenstein',
           'Lithuania','Luxembourg','Malta','Netherlands','Norway','Poland','Portugal','Romania','Slovakia',
           'Slovenia','Spain','Sweden'];
    return in_array($c, $eu, true) ? '€' : '$';
}

/**
 * "custom hoodies, 50-100 pieces" - or the neutral fallback when the form
 * never captured either. Never invents a product.
 */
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
