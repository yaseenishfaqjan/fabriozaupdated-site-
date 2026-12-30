<?php
/**
 * FABRIOZA private portfolio - schema, auth, signed media URLs, activity log.
 *
 * Design notes that are load-bearing:
 *
 * - The access password is bcrypt in `portfolio_settings`, never in code and
 *   never in the frontend. It is changed from /admin/portfolio.php.
 * - Media lives OUTSIDE the web root (/var/data/portfolio/derived). It is
 *   reachable only through api/portfolio-media.php with an HMAC-signed,
 *   short-lived URL, so a copied link stops working quickly and cannot be
 *   passed on. The signing key is generated once and stored in settings.
 * - The visitor session cookie is SEPARATE from the admin one (FABPF vs
 *   FABADMIN) and scoped to /, so a portfolio visitor can never inherit
 *   admin state.
 * - Rate limiting reuses crm_rate_limit_ok() but with a PREFIXED key. That
 *   table is keyed on ip_hash alone, so an unprefixed key would let five bad
 *   portfolio passwords lock the same visitor out of the quote form - and
 *   vice versa. The two counters must stay independent.
 */

require_once __DIR__ . '/db.php';

const PF_COOKIE      = 'FABPF';
const PF_SESSION_DAYS = 7;
const PF_TILES_PER_SECTION = 24;
const PF_URL_TTL     = 900;          // signed media URL lifetime, seconds
const PF_MEDIA_ROOT  = '/var/data/portfolio/derived';
const PF_ORIGINALS   = '/var/data/portfolio/originals';

/* ---------- schema ----------------------------------------------------- */

function pf_migrate(PDO $db): void {
    $db->exec('CREATE TABLE IF NOT EXISTS portfolio_settings (
        k TEXT PRIMARY KEY,
        v TEXT,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP)');

    $db->exec('CREATE TABLE IF NOT EXISTS portfolio_visitors (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        lead_id     INTEGER,
        name        TEXT NOT NULL,
        email       TEXT NOT NULL,
        company     TEXT,
        country     TEXT,
        ip_country  TEXT,
        whatsapp    TEXT,
        user_agent  TEXT,
        ip_hash     TEXT,
        token_id    INTEGER,
        first_seen  DATETIME DEFAULT CURRENT_TIMESTAMP,
        last_seen   DATETIME DEFAULT CURRENT_TIMESTAMP,
        visits      INTEGER DEFAULT 1)');
    $db->exec('CREATE UNIQUE INDEX IF NOT EXISTS pf_visitors_email
               ON portfolio_visitors(LOWER(email))');

    /* Added after the table shipped, so it is an ALTER and not part of the
       CREATE above: an existing database already has the table and skips a
       changed CREATE ... IF NOT EXISTS entirely. SQLite has no
       "ADD COLUMN IF NOT EXISTS" and re-adding throws, so read the columns. */
    $cols = [];
    foreach ($db->query('PRAGMA table_info(portfolio_visitors)') as $c) { $cols[] = $c['name']; }
    if (!in_array('revoked_at', $cols, true)) {
        $db->exec('ALTER TABLE portfolio_visitors ADD COLUMN revoked_at DATETIME');
    }

    $db->exec('CREATE TABLE IF NOT EXISTS portfolio_tokens (
        id           INTEGER PRIMARY KEY AUTOINCREMENT,
        token        TEXT NOT NULL UNIQUE,
        label        TEXT,
        created_at   DATETIME DEFAULT CURRENT_TIMESTAMP,
        expires_at   DATETIME,
        revoked_at   DATETIME,
        uses         INTEGER DEFAULT 0,
        last_used_at DATETIME)');

    $db->exec('CREATE TABLE IF NOT EXISTS portfolio_activity (
        id         INTEGER PRIMARY KEY AUTOINCREMENT,
        visitor_id INTEGER NOT NULL,
        at         DATETIME DEFAULT CURRENT_TIMESTAMP,
        event      TEXT NOT NULL,
        detail     TEXT)');
    $db->exec('CREATE INDEX IF NOT EXISTS pf_activity_visitor
               ON portfolio_activity(visitor_id, at)');

    /* Admin "hide this image" toggle. Keyed on the derived path so a hidden
       file stays hidden when the build script re-runs. */
    $db->exec('CREATE TABLE IF NOT EXISTS portfolio_hidden (
        path      TEXT PRIMARY KEY,
        hidden_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        reason    TEXT)');

    /* WHICH LEAD DOES THIS KEY BELONG TO?
     *
     * Until now: nobody knew. The outreach tool wrote the id into the LABEL
     * ("Acme - #123") and admin/emails.php reconstructs the owner from that
     * string plus an address match, with its own comment recording the cost:
     * "0 of 462 email rows could ever match" the obvious join, and "21 of 93
     * tokens predate the #id label format".
     *
     * A label is a human caption. Reusing a lead's existing key, deciding
     * whether THAT lead has opened it, and showing it on the lead page all
     * need a real foreign key, so here it is. Additive and nullable: every
     * existing token keeps working and the old heuristics still cover the
     * ones that predate this. */
    $cols = [];
    foreach ($db->query('PRAGMA table_info(portfolio_tokens)') as $c) {
        $cols[] = $c['name'];
    }
    if (!in_array('lead_id', $cols, true)) {
        $db->exec('ALTER TABLE portfolio_tokens ADD COLUMN lead_id INTEGER');
        /* Backfill from the only mapping that ever existed. Anchored to the
           END of the label, because a company name may contain a #. */
        $db->exec("UPDATE portfolio_tokens
                      SET lead_id = CAST(replace(substr(label, instr(label, '#') + 1), ' ', '') AS INTEGER)
                    WHERE lead_id IS NULL
                      AND label LIKE '%#%'
                      AND CAST(replace(substr(label, instr(label, '#') + 1), ' ', '') AS INTEGER) > 0");
    }
    $db->exec('CREATE INDEX IF NOT EXISTS pf_tokens_lead ON portfolio_tokens(lead_id)');
}

function pf_get(PDO $db, string $k, ?string $default = null): ?string {
    $s = $db->prepare('SELECT v FROM portfolio_settings WHERE k = ?');
    $s->execute([$k]);
    $v = $s->fetchColumn();
    $s->closeCursor();          // see crm_rate_limit_ok() - an open cursor
    return $v === false ? $default : (string)$v;   // holds a read snapshot
}

function pf_set(PDO $db, string $k, ?string $v): void {
    $db->prepare('INSERT INTO portfolio_settings (k, v, updated_at)
                  VALUES (?,?,CURRENT_TIMESTAMP)
                  ON CONFLICT(k) DO UPDATE SET v = excluded.v,
                      updated_at = CURRENT_TIMESTAMP')->execute([$k, $v]);
}

/** HMAC key for signed media URLs. Generated once, never shown anywhere. */
function pf_signing_key(PDO $db): string {
    $k = pf_get($db, 'signing_key');
    if (!$k) { $k = bin2hex(random_bytes(32)); pf_set($db, 'signing_key', $k); }
    return $k;
}

/* ---------- access ------------------------------------------------------ */

function pf_password_set(PDO $db): bool { return (bool)pf_get($db, 'password_hash'); }

function pf_password_ok(PDO $db, string $plain): bool {
    $h = pf_get($db, 'password_hash');
    if (!$h) { return false; }
    $exp = pf_get($db, 'password_expires');
    if ($exp && strtotime($exp . ' 23:59:59') < time()) { return false; }
    return password_verify($plain, $h);
}

function pf_password_change(PDO $db, string $plain, ?string $expires): void {
    pf_set($db, 'password_hash', password_hash($plain, PASSWORD_BCRYPT));
    pf_set($db, 'password_expires', $expires ?: null);
}

/* ---------- visitor session -------------------------------------------- */

function pf_session_start(): void {
    if (session_status() === PHP_SESSION_ACTIVE) { return; }
    $secure = (($_SERVER['HTTP_X_FORWARDED_PROTO'] ?? '') === 'https')
        || (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off');
    session_set_cookie_params([
        'lifetime' => PF_SESSION_DAYS * 86400,
        'path'     => '/',
        'secure'   => $secure,
        'httponly' => true,
        // Lax, not Strict: a client clicks their personal link from an email
        // or WhatsApp, and Strict would drop the cookie on that first
        // cross-site navigation and ask them to sign in again.
        'samesite' => 'Lax',
    ]);
    session_name(PF_COOKIE);
    session_start();
}

/* REVOCATION IS CHECKED ON EVERY REQUEST, NOT ONLY AT SIGN-IN.

   Before this, access was a number sitting in the session and nothing looked
   at it again. Revoking a personal link stopped the NEXT person signing in
   with it and did nothing to whoever was already inside: they kept the whole
   gallery for the rest of a 7-day session. "Revoke" did markedly less than
   the word promises, which is the worst kind of security control.

   Two things withdraw access now:
     - the visitor row is revoked - one person, however they got in;
     - the token they signed in through was revoked - everyone on that link.

   Pass $db to enforce it. Without $db the old session-only behaviour remains,
   which is right for a caller with no database handle that only needs to know
   whether a session exists at all. */
function pf_visitor_id(?PDO $db = null): ?int {
    pf_session_start();
    $id = $_SESSION['pf_visitor'] ?? null;
    if (!$id) { return null; }
    $id = (int)$id;
    if ($db === null) { return $id; }

    $s = $db->prepare('SELECT v.revoked_at AS v_rev, t.revoked_at AS t_rev
                       FROM portfolio_visitors v
                       LEFT JOIN portfolio_tokens t ON t.id = v.token_id
                       WHERE v.id = ?');
    $s->execute([$id]);
    $r = $s->fetch(PDO::FETCH_ASSOC);
    $s->closeCursor();

    /* A visitor row that has vanished counts as revoked rather than allowed:
       the safer reading when the record backing the session is gone. */
    if (!$r || !empty($r['v_rev']) || !empty($r['t_rev'])) {
        /* Destroyed, not merely reported signed out - otherwise the session
           survives and every later request repeats this query. */
        $_SESSION = [];
        if (session_status() === PHP_SESSION_ACTIVE) { session_destroy(); }
        return null;
    }
    return $id;
}

function pf_signed_in(?PDO $db = null): bool { return pf_visitor_id($db) !== null; }

function pf_visitor_revoke(PDO $db, int $id, bool $revoke = true): void {
    $db->prepare('UPDATE portfolio_visitors SET revoked_at = ' .
                 ($revoke ? 'CURRENT_TIMESTAMP' : 'NULL') . ' WHERE id = ?')
       ->execute([$id]);
}

/* ---------- visitors ---------------------------------------------------- */

function pf_visitor_upsert(PDO $db, array $d): int {
    $email = strtolower(trim($d['email']));
    $s = $db->prepare('SELECT id FROM portfolio_visitors WHERE LOWER(email) = ?');
    $s->execute([$email]);
    $id = $s->fetchColumn();
    $s->closeCursor();

    if ($id) {
        $db->prepare('UPDATE portfolio_visitors
                      SET last_seen = CURRENT_TIMESTAMP, visits = visits + 1,
                          name = COALESCE(NULLIF(?,""), name),
                          company = COALESCE(NULLIF(?,""), company),
                          country = COALESCE(NULLIF(?,""), country),
                          whatsapp = COALESCE(NULLIF(?,""), whatsapp),
                          user_agent = ?, ip_hash = ?
                      WHERE id = ?')
           ->execute([$d['name'], $d['company'], $d['country'], $d['whatsapp'],
                      $d['user_agent'], $d['ip_hash'], $id]);
        return (int)$id;
    }
    $db->prepare('INSERT INTO portfolio_visitors
        (lead_id,name,email,company,country,ip_country,whatsapp,user_agent,ip_hash,token_id)
        VALUES (?,?,?,?,?,?,?,?,?,?)')
       ->execute([$d['lead_id'] ?? null, $d['name'], $email, $d['company'],
                  $d['country'], $d['ip_country'] ?? null, $d['whatsapp'],
                  $d['user_agent'], $d['ip_hash'], $d['token_id'] ?? null]);
    return (int)$db->lastInsertId();
}

function pf_log(PDO $db, int $visitorId, string $event, string $detail = ''): void {
    try {
        $db->prepare('INSERT INTO portfolio_activity (visitor_id, event, detail)
                      VALUES (?,?,?)')->execute([$visitorId, $event, $detail]);
    } catch (Throwable $e) {
        // Tracking must never break the page the client came to look at.
        crm_file_log('pf_log failed: ' . $e->getMessage());
    }
}

/* ---------- personal client links -------------------------------------- */

function pf_token_create(PDO $db, string $label, ?string $expires): string {
    $t = rtrim(strtr(base64_encode(random_bytes(18)), '+/', '-_'), '=');
    $db->prepare('INSERT INTO portfolio_tokens (token, label, expires_at)
                  VALUES (?,?,?)')->execute([$t, $label, $expires ?: null]);
    return $t;
}

/** Returns the token row if usable, else null. Never says which test failed. */
function pf_token_valid(PDO $db, string $token): ?array {
    $s = $db->prepare('SELECT * FROM portfolio_tokens WHERE token = ?');
    $s->execute([$token]);
    $r = $s->fetch(PDO::FETCH_ASSOC);
    $s->closeCursor();
    if (!$r) { return null; }
    if (!empty($r['revoked_at'])) { return null; }
    if (!empty($r['expires_at']) && strtotime($r['expires_at'] . ' 23:59:59') < time()) { return null; }
    return $r;
}

function pf_token_used(PDO $db, int $id): void {
    $db->prepare('UPDATE portfolio_tokens
                  SET uses = uses + 1, last_used_at = CURRENT_TIMESTAMP
                  WHERE id = ?')->execute([$id]);
}

/* ---------- one private link per lead ---------------------------------- *
 *
 * Everything below exists so that a lead has ONE key for its whole life.
 * The thank-you email, a later outreach email and a sequence follow-up all
 * call pf_token_for_lead() and all get the same string back. Three different
 * links to the same person is how somebody decides the first one was a fake.
 *
 * OFF BY DEFAULT. pf_auto_link_enabled() is the switch, and nothing sends a
 * link until it is turned on.
 */

/** Master switch. Default OFF: a new deployment must opt in deliberately. */
function pf_auto_link_enabled(PDO $db): bool {
    return pf_get($db, 'auto_link_enabled', '0') === '1';
}

/** Days a thank-you link stays usable. */
function pf_auto_link_days(PDO $db): int {
    $d = (int)pf_get($db, 'auto_link_days', '14');
    return ($d > 0 && $d <= 365) ? $d : 14;
}

/** Leads scoring below this get the ordinary thank-you and no link. */
function pf_auto_link_min_score(PDO $db): int {
    return max(0, (int)pf_get($db, 'auto_link_min_score', '0'));
}

/* OUR OWN ADDRESSES, AND ROWS THAT ARE OUR OWN TESTING.
 *
 * This is the canonical copy. tools/outreach_send.php held the only version
 * until now, and that file is NOT in the Docker image - it is copied in and
 * run by hand - so nothing shipped could import it. A second hand-written
 * copy here is exactly how the two drift and somebody's own inbox ends up
 * on a customer mailing. */
const PF_OWN_ADDRESSES = ['info@fabrioza.com', 'fabriozadotcom@gmail.com',
                          'yasinishfaqllc5@gmail.com', 'yaseenchoudhary898@gmail.com'];
const PF_TEST_WORDS    = '/\b(test|tets)\b|fabrioza|storehouse/i';

/* Addresses that are machinery, not people. Mailing one is how a loop starts. */
const PF_ROLE_LOCALPARTS = ['noreply', 'no-reply', 'donotreply', 'do-not-reply',
                            'mailer-daemon', 'postmaster', 'abuse', 'bounce', 'bounces'];

/**
 * May this lead be sent a private portfolio link?
 *
 * Returns [bool $ok, string $reason]. The reason is for the log and the admin
 * page; it is never shown to the lead.
 */
function pf_lead_may_get_link(PDO $db, array $lead): array {
    $email = strtolower(trim((string)($lead['email'] ?? '')));
    if ($email === '' || !filter_var($email, FILTER_VALIDATE_EMAIL)) {
        return [false, 'no usable email address'];
    }
    [$local, $domain] = array_pad(explode('@', $email, 2), 2, '');

    if ($domain === 'fabrioza.com')                             return [false, 'our own domain'];
    if (in_array($email, PF_OWN_ADDRESSES, true))               return [false, 'our own address'];
    if (in_array($local, PF_ROLE_LOCALPARTS, true))             return [false, 'role address'];
    if (strtolower((string)($lead['status'] ?? '')) === 'spam') return [false, 'marked spam'];

    /* Matches on what somebody TYPED, not on the address, which is how the
       internal rows are actually recognisable. */
    if (preg_match(PF_TEST_WORDS, (string)($lead['name'] ?? '') . ' ' . (string)($lead['company'] ?? ''))) {
        return [false, 'internal or test row'];
    }

    $min = pf_auto_link_min_score($db);
    if ($min > 0 && (int)($lead['lead_score'] ?? 0) < $min) {
        return [false, 'score ' . (int)($lead['lead_score'] ?? 0) . ' below floor ' . $min];
    }
    return [true, ''];
}

/**
 * The existing usable token for this PERSON, or null. Never creates one.
 *
 * Keyed on the lead id AND on every other lead row carrying the same address,
 * because one person is routinely several rows: the outreach tool's own
 * comment records "one address had THREE rows". Keying on the id alone would
 * hand somebody who enquires twice two different private links, and a second
 * link that looks nothing like the first is how a real buyer decides the
 * first one was a phishing attempt.
 *
 * $email is optional so a caller holding only an id still works.
 */
function pf_lead_token(PDO $db, int $leadId, string $email = ''): ?array {
    $email = strtolower(trim($email));
    if ($leadId <= 0 && $email === '') { return null; }

    if ($email !== '') {
        $s = $db->prepare('SELECT t.* FROM portfolio_tokens t
                            WHERE t.revoked_at IS NULL
                              AND (t.lead_id = ?
                                   OR t.lead_id IN (SELECT id FROM leads
                                                     WHERE lower(trim(email)) = ?))
                            ORDER BY t.id DESC');
        $s->execute([$leadId, $email]);
    } else {
        $s = $db->prepare('SELECT * FROM portfolio_tokens
                            WHERE lead_id = ? AND revoked_at IS NULL
                            ORDER BY id DESC');
        $s->execute([$leadId]);
    }
    $rows = $s->fetchAll(PDO::FETCH_ASSOC);
    $s->closeCursor();

    foreach ($rows as $r) {
        /* Reuse pf_token_valid rather than re-testing expiry here: one place
           decides what "usable" means, so a change to that rule cannot leave
           this function behind. */
        if (pf_token_valid($db, (string)$r['token'])) { return $r; }
    }
    return null;
}

/**
 * The lead's link, reused if it has one and created if not.
 *
 * Returns the token row, or null when the lead is not eligible. Never throws:
 * a thank-you email that fails to send because the link lookup broke is a far
 * worse outcome than one without a link.
 */
function pf_token_for_lead(PDO $db, int $leadId, array $lead): ?array {
    try {
        if ($leadId <= 0) { return null; }
        [$ok, ] = pf_lead_may_get_link($db, $lead);
        if (!$ok) { return null; }

        $existing = pf_lead_token($db, $leadId, (string)($lead['email'] ?? ''));
        if ($existing) { return $existing; }

        /* Same label shape the outreach tool writes, so the admin list reads
           the same whichever path created the key, and so the pre-lead_id
           heuristics in admin/emails.php still recognise it. */
        $label   = trim(((string)($lead['company'] ?: $lead['name']) ?: 'lead') . ' - #' . $leadId);
        $expires = date('Y-m-d', time() + pf_auto_link_days($db) * 86400);
        $token   = pf_token_create($db, $label, $expires);
        $db->prepare('UPDATE portfolio_tokens SET lead_id = ? WHERE token = ?')
           ->execute([$leadId, $token]);

        return pf_token_valid($db, $token);
    } catch (Throwable $e) {
        error_log('pf_token_for_lead failed for lead ' . $leadId . ': ' . $e->getMessage());
        return null;
    }
}

/** The full URL for a token row. */
function pf_token_url(array $tok): string {
    return 'https://fabrioza.com/portfolio?key=' . (string)$tok['token'];
}

/**
 * Has this lead opened its link?
 *
 * Reads the token's own use counter, not the "Portfolio Access" lead that a
 * sign-in creates. That row belongs to a different lead id, which is why the
 * obvious join in admin/emails.php returns zero rows.
 */
function pf_lead_opened(PDO $db, int $leadId, string $email = ''): bool {
    $t = pf_lead_token($db, $leadId, $email);
    return $t !== null && (int)$t['uses'] > 0;
}

/* ---------- ONE shared link, for replies typed by hand ------------------ *
 *
 * The per-lead keys above are for mail the SYSTEM sends: it knows the lead id
 * and can mint a key. Replying to an incoming email in Gmail, by hand, is a
 * different job - there is no lead id in your hand and no admin page open, and
 * minting a key per reply means a trip to the admin before every single one.
 *
 * So there is one durable link, created once and reused forever, that can be
 * pasted into any reply.
 *
 * WHAT IT COSTS, stated plainly rather than buried: a shared link is only as
 * private as the people who hold it. Anyone who is forwarded it can open it.
 * Two things limit the damage, and neither is an accident:
 *   - the sign-in form still demands a name, an email and a country before
 *     anything is shown, token or no token, so every visitor is still
 *     identified and still appears in the CRM;
 *   - it is a normal row in portfolio_tokens, so revoking it in
 *     /admin/portfolio.php kills it everywhere at once, and issuing a fresh
 *     one is one click.
 * If a link does leak, revoke and re-issue; do not hand out per-lead keys to
 * compensate, because that puts you back to minting one per reply.
 */
const PF_SHARED_LABEL = 'Shared - email replies';

/**
 * The shared link, created on first use and reused after that.
 *
 * lead_id stays NULL deliberately: it belongs to no one lead, and writing a
 * lead id on it would make pf_lead_token() hand this shared key to that lead
 * as though it were private.
 */
function pf_shared_token(PDO $db): ?array {
    try {
        $s = $db->prepare('SELECT * FROM portfolio_tokens
                            WHERE label = ? AND lead_id IS NULL AND revoked_at IS NULL
                            ORDER BY id DESC');
        $s->execute([PF_SHARED_LABEL]);
        $rows = $s->fetchAll(PDO::FETCH_ASSOC);
        $s->closeCursor();
        foreach ($rows as $r) {
            if (pf_token_valid($db, (string)$r['token'])) { return $r; }
        }
        /* No expiry. A link pasted into an email thread months ago should still
           work when the buyer finally comes back to it; the revoke button is
           the control here, not a clock. */
        $t = pf_token_create($db, PF_SHARED_LABEL, null);
        return pf_token_valid($db, $t);
    } catch (Throwable $e) {
        error_log('pf_shared_token failed: ' . $e->getMessage());
        return null;
    }
}

/** The shared link as a URL, or '' if it could not be made. */
function pf_shared_link(PDO $db): string {
    $t = pf_shared_token($db);
    return $t ? pf_token_url($t) : '';
}

/**
 * The portfolio paragraph, as HTML, for any email that offers the link.
 *
 * ONE copy. send-email.php, custom-fabric.php and team-design.php all render
 * this, so the wording of a promise made to a customer cannot drift between
 * three files - which is exactly how the two halves of this product drifted
 * before.
 */
function pf_link_block_html(string $link, bool $compact = false): string {
    if ($link === '') { return ''; }
    $u = htmlspecialchars($link, ENT_QUOTES, 'UTF-8');
    /* A follow-up is a nudge, not a first introduction: one sentence, no
       button. The wording still says the link is personal, because it is. */
    if ($compact) {
        return "<p>If it helps, here is your private link to our factory "
             . "portfolio - photos and video of real production. It is personal "
             . "to you: <a href='$u' style='color:#4A7C59'>$u</a></p>\n";
    }
    return "<p>In the meantime, you can see our previous production through your "
         . "private portfolio link below. The link is personal to you, so please "
         . "don't share it:</p>\n"
         . "<p style='margin:18px 0'><a href='$u' style='display:inline-block;padding:13px 22px;"
         . "background:#4A7C59;color:#ffffff;text-decoration:none;font-weight:600;"
         . "font-size:14px;border-radius:5px'>Open my private portfolio</a></p>\n"
         . "<p style='font-size:12px;color:#5b6168;word-break:break-all'>$u</p>\n";
}

/* ---------- signed media URLs ------------------------------------------ */

/**
 * A relative path under PF_MEDIA_ROOT, signed and time-limited.
 * The path is part of the signature, so a visitor cannot edit it to reach
 * another file - including one an admin has hidden.
 */
function pf_media_url(PDO $db, string $relPath, int $ttl = PF_URL_TTL): string {
    $exp = time() + $ttl;
    $sig = hash_hmac('sha256', $relPath . '|' . $exp, pf_signing_key($db));
    return '/api/portfolio-media.php?p=' . rawurlencode($relPath)
         . '&e=' . $exp . '&s=' . $sig;
}

function pf_media_verify(PDO $db, string $relPath, string $exp, string $sig): bool {
    if (!ctype_digit($exp) || (int)$exp < time()) { return false; }
    $want = hash_hmac('sha256', $relPath . '|' . (int)$exp, pf_signing_key($db));
    return hash_equals($want, $sig);
}

/**
 * Resolve a relative path to a real file under PF_MEDIA_ROOT.
 * Returns null if it escapes the root, does not exist, or is hidden.
 * realpath() is what stops "../../etc/passwd" - a string check on ".." is
 * not enough once URL-decoding and symlinks are involved.
 */
function pf_media_path(PDO $db, string $relPath): ?string {
    $full = realpath(PF_MEDIA_ROOT . '/' . $relPath);
    $root = realpath(PF_MEDIA_ROOT);
    if ($full === false || $root === false) { return null; }
    if (strncmp($full, $root . DIRECTORY_SEPARATOR, strlen($root) + 1) !== 0) { return null; }
    if (!is_file($full)) { return null; }
    $s = $db->prepare('SELECT 1 FROM portfolio_hidden WHERE path = ?');
    $s->execute([$relPath]);
    $hidden = (bool)$s->fetchColumn();
    $s->closeCursor();
    return $hidden ? null : $full;
}

/* ------------------------------------------------------------------ */
/*  Gallery                                                            */
/* ------------------------------------------------------------------ */

/**
 * Turns a derived-media folder name into a readable title.
 * `01-dtf-printing` -> `DTF Printing`. The numeric prefix only exists to
 * order the folders on disk and must never reach the member.
 */
function pf_pretty(string $dir): string {
    $t = preg_replace('/^\d+[-_]/', '', $dir);
    $t = str_replace(['-', '_'], ' ', (string)$t);
    $t = ucwords(trim($t));
    // ucwords capitalises EVERY word: `03-cut-and-sew` came out "Cut And Sew".
    // Small words stay lower-case unless they lead the title.
    $t = preg_replace_callback(
        '/(?<!^)\b(And|Or|The|Of|With|In|For|To|A|An|On|By)\b/',
        static function (array $m): string { return strtolower($m[1]); },
        (string)$t
    );
    // Acronyms the title-caser would otherwise lower-case into nonsense.
    foreach (['Dtf'=>'DTF','Dtg'=>'DTG','Moq'=>'MOQ','Pvc'=>'PVC','Oem'=>'OEM','Uk'=>'UK','Usa'=>'USA'] as $k=>$v) {
        $t = preg_replace('/\b' . $k . '\b/', $v, $t);
    }
    return $t;
}

/**
 * Reads the published media tree into categories ready to render.
 *
 * Returns [] when nothing is published, so the caller shows the empty state
 * rather than an empty grid. A category whose every file is hidden by admin
 * disappears entirely - a heading over nothing reads as a broken page.
 *
 * A category MAY carry a manifest.json ({title, blurb}); when it does not,
 * the folder name is used. The media build script writes the manifest, but
 * the page must not depend on it having run.
 */
function pf_e($v): string { return htmlspecialchars((string)$v, ENT_QUOTES, 'UTF-8'); }

/** Paths the admin has hidden. A missing table must not blank the gallery. */
function pf_hidden_set(PDO $db): array {
    $hidden = [];
    try {
        foreach ($db->query('SELECT path FROM portfolio_hidden') as $r) { $hidden[$r['path']] = true; }
    } catch (Throwable $e) { /* a missing table must not blank the gallery */ }
    return $hidden;
}

/** Title and blurb for one category directory. */
/* Returns [title, blurb, parent, alt]. The two extra entries are appended
   rather than returned as a keyed array so that the existing
   `[$title, $blurb] = pf_dir_meta(...)` destructuring keeps working untouched.

   'parent' names the section this one sits under. The gallery itself is FLAT -
   pf_categories globs one level - and nesting it properly would mean changing
   discovery, slugs, the section endpoint and the filter strip. A sub-category
   is therefore a section of its own, ordered to sit beside its parent, with
   the parent's name shown above the heading. Presentation, not hierarchy, and
   the folder name is what controls the ordering. */
function pf_dir_meta(string $dir, string $slug): array {
    $title  = pf_pretty($slug);
    $blurb  = '';
    $parent = '';
    $alt    = '';
    if (is_file($dir . '/manifest.json')) {
        $m = json_decode((string)file_get_contents($dir . '/manifest.json'), true);
        if (is_array($m)) {
            $title  = trim((string)($m['title'] ?? $title)) ?: $title;
            $blurb  = trim((string)($m['blurb'] ?? ''));
            $parent = trim((string)($m['parent'] ?? ''));
            $alt    = trim((string)($m['alt'] ?? ''));
        }
    }
    return [$title, $blurb, $parent, $alt];
}

/**
 * The files of one category, in order, WITHOUT signing anything.
 *
 * Signing is deliberately not done here. Each item costs one HMAC per
 * rendition, so signing a whole category up front and then showing 24 of it
 * meant ~6,100 HMACs and ~900 KB of URLs in the HTML on every page load for a
 * library this size. The caller slices first and signs only what it renders.
 */
/* "…, Sialkot" + " - photo 07". The number comes from the FILENAME where it
   has one (varsity-jacket-photo-07 -> 07), because that is the number the
   owner's own library uses and it survives a rebuild; only where the name
   carries none does it fall back to the position on the page, which would
   otherwise shift every time an image is hidden. */
function pf_alt_text(string $base, string $file, int $position): string {
    $stem = preg_replace('/\.[a-z0-9]+$/i', '', $file);

    // Trailing number first: varsity-jacket-photo-07 -> "photo 7".
    if (preg_match('/-(\d{1,4})$/', $stem, $m)) {
        return $base . ' - photo ' . (int)$m[1];
    }
    // A number anywhere else still names the photo in the owner's library:
    // varsity-jacket-photo-50-worn is their photo 50, not an unnamed one.
    if (preg_match_all('/(\d{1,4})/', $stem, $m) && $m[1]) {
        return $base . ' - photo ' . (int)$m[1][0];
    }
    // No number at all. The filename is descriptive
    // (varsity-jackets-navy-team-embroidered-bulk-packed), so SAY that rather
    // than inventing a position: position numbers shift whenever an image is
    // hidden, and they collide with the real photo numbers above - which is
    // exactly how two of fifty images ended up sharing one alt string.
    $words = trim(preg_replace('/[^a-z0-9]+/i', ' ', $stem));
    // Repeated, not once: "varsity jacket satin black..." must lose both
    // leading words, or the alt reads "... Sialkot - jacket satin black...".
    $words = trim(preg_replace('/^((varsity|jackets?|photo|video|fabrioza)\s+)+/i', '', $words));
    return $words !== '' ? $base . ' - ' . $words : $base . ' - photo ' . $position;
}

function pf_file_list(string $dir, string $slug, array $hidden): array {
    // An image that serves as a video's poster is NOT a tile of its own:
    // `line-walk.webp` beside `line-walk.mp4` rendered the same frame twice.
    // Resolved BEFORE the loop, because glob returns the poster first.
    $posters = [];
    foreach ((array)glob($dir . '/*.mp4') as $vid) {
        $vs = preg_replace('/\.mp4$/i', '', basename($vid));
        foreach (['webp','avif','jpg','jpeg','png'] as $pe) {
            if (is_file($dir . '/' . $vs . '.' . $pe)) { $posters[$vs . '.' . $pe] = true; }
        }
    }

    $out = [];
    foreach ((array)glob($dir . '/*.{webp,avif,jpg,jpeg,png,mp4}', GLOB_BRACE) as $file) {
        $name = basename($file);
        if (isset($hidden[$slug . '/' . $name])) { continue; }
        if (isset($posters[$name])) { continue; }
        // Size variants are reached through srcset on the base image, not
        // listed as separate tiles.
        if (preg_match('/-(?:400|800|1600)w\.[a-z0-9]+$/i', $name)) { continue; }
        $out[] = [
            'name'  => $name,
            'stem'  => preg_replace('/\.[a-z0-9]+$/i', '', $name),
            'ext'   => strtolower((string)pathinfo($name, PATHINFO_EXTENSION)),
            'video' => (bool)preg_match('/\.mp4$/i', $name),
        ];
    }
    return $out;
}

/** Sign and decorate the given files. Only these cost an HMAC. */
function pf_build_items(PDO $db, string $dir, string $slug, string $title, string $altBase,
                        array $hidden, array $files, int $ttl): array {
    $items = [];
    $i = 0;
    /* Belt and braces: whatever pf_alt_text returns, no two images on one page
       may share an alt string. A screen reader announcing "photo 7" twice is
       the failure this is here to make impossible. */
    $usedAlt = [];
    foreach ($files as $f) {
        $i++;
        $srcset = [];
        if (!$f['video']) {
            foreach ([400, 800, 1600] as $w) {
                $v = $f['stem'] . '-' . $w . 'w.' . $f['ext'];
                if (is_file($dir . '/' . $v) && !isset($hidden[$slug . '/' . $v])) {
                    $srcset[] = pf_media_url($db, $slug . '/' . $v, $ttl) . ' ' . $w . 'w';
                }
            }
        }
        $poster = null;
        if ($f['video']) {
            foreach (['webp','avif','jpg','jpeg','png'] as $pe) {
                $p = $f['stem'] . '.' . $pe;
                if (is_file($dir . '/' . $p) && !isset($hidden[$slug . '/' . $p])) {
                    $poster = pf_media_url($db, $slug . '/' . $p, $ttl); break;
                }
            }
        }
        $alt = pf_alt_text($altBase !== '' ? $altBase : $title . ' produced by FABRIOZA',
                           $f['name'], $i);
        if (isset($usedAlt[$alt])) { $alt .= ' (' . $i . ')'; }
        $usedAlt[$alt] = true;

        $items[] = [
            'url'    => pf_media_url($db, $slug . '/' . $f['name'], $ttl),
            'srcset' => implode(', ', $srcset),
            'video'  => $f['video'],
            'poster' => $poster,
            'rel'    => $slug . '/' . $f['name'],
            // Alt text describes the WORK, never a client or a brand.
            // A section may set its own stem in manifest.json; the photo's own
            // number is appended so no two images on a page share alt text,
            // which is what a screen reader and an image crawler both need.
            'alt'    => $alt,
        ];
    }
    return $items;
}

/**
 * Every category, each carrying its FIRST $limit items plus the real `total`.
 * The rest of a section is fetched by portfolio-section.php when the visitor
 * presses "Show all".
 */
function pf_categories(PDO $db, int $ttl = PF_URL_TTL, int $limit = PF_TILES_PER_SECTION): array {
    if (!is_dir(PF_MEDIA_ROOT)) { return []; }
    $hidden = pf_hidden_set($db);
    $out = [];
    foreach ((array)glob(PF_MEDIA_ROOT . '/*', GLOB_ONLYDIR) as $dir) {
        $slug = basename($dir);
        if ($slug === '' || $slug[0] === '.') { continue; }
        [$title, $blurb, $parent, $altBase] = pf_dir_meta($dir, $slug);
        $files = pf_file_list($dir, $slug, $hidden);
        if (!$files) { continue; }
        $total = count($files);
        $shown = ($limit > 0 && $total > $limit) ? array_slice($files, 0, $limit) : $files;
        $out[] = [
            'slug'  => $slug,
            'title' => $title,
            'blurb' => $blurb,
            'parent' => $parent,
            'total' => $total,
            'items' => pf_build_items($db, $dir, $slug, $title, $altBase, $hidden, $shown, $ttl),
        ];
    }
    return $out;
}

/**
 * One category from $offset onwards. Returns null for anything that is not a
 * real category directory directly under PF_MEDIA_ROOT - the slug arrives from
 * the browser, so it is checked against the resolved path, never trusted.
 */
function pf_section(PDO $db, string $slug, int $offset, int $ttl = PF_URL_TTL): ?array {
    if (!preg_match('/^[A-Za-z0-9][A-Za-z0-9._-]*$/', $slug)) { return null; }
    $dir  = PF_MEDIA_ROOT . '/' . $slug;
    $real = realpath($dir);
    $root = realpath(PF_MEDIA_ROOT);
    if ($real === false || $root === false || dirname($real) !== $root || !is_dir($real)) {
        return null;
    }
    [$title, , $parent, $altBase] = pf_dir_meta($dir, $slug);
    $hidden = pf_hidden_set($db);
    $files  = pf_file_list($dir, $slug, $hidden);
    $total  = count($files);
    $rest   = $offset > 0 ? array_slice($files, $offset) : $files;
    return [
        'slug'  => $slug,
        'title' => $title,
        'total' => $total,
        'items' => pf_build_items($db, $dir, $slug, $title, $altBase, $hidden, $rest, $ttl),
    ];
}

/**
 * One tile. ONE implementation, used by the page and by the "Show all"
 * endpoint - a second copy written in JavaScript would drift from this one the
 * first time a tile gains an attribute.
 */
function pf_tile_html(array $it, string $catTitle, string $catSlug): string {
    $h  = '<button class="pf-tile" type="button"'
        . ' data-full="' . pf_e($it['url']) . '"'
        . ' data-video="' . ($it['video'] ? '1' : '0') . '"'
        . ' data-cat="' . pf_e($catSlug) . '"'
        . ' aria-label="Open ' . pf_e($catTitle) . ' image">';
    if ($it['video']) {
        // preload="none", not "metadata". The poster already fills the tile,
        // and metadata preload fired one request per clip - 108 of them in the
        // largest section before a visitor had pressed anything.
        $h .= '<video src="' . pf_e($it['url']) . '"'
            . ($it['poster'] ? ' poster="' . pf_e($it['poster']) . '"' : '')
            . ' muted playsinline preload="none"></video><span class="pf-play">Video</span>';
    } else {
        $h .= '<img src="' . pf_e($it['url']) . '"'
            . ($it['srcset'] !== ''
                ? ' srcset="' . pf_e($it['srcset']) . '" sizes="(max-width:700px) 46vw, 230px"'
                : '')
            . ' alt="' . pf_e($it['alt']) . '" loading="lazy" decoding="async">';
    }
    return $h . '</button>';
}
