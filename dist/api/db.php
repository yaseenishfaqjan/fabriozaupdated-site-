<?php
/**
 * FABRIOZA CRM - SQLite data layer (Phase A).
 *
 * The database file lives OUTSIDE the web root (/var/data, a named Docker
 * volume) so it can never be fetched over HTTP. Schema is created lazily on
 * first connection; PRAGMA user_version tracks migrations.
 *
 * Env:
 *   CRM_DATA_DIR  (default /var/data)
 *   CRM_IP_SALT   (TODO(fabrioza): set a random secret in the VPS .env so
 *                  IP hashes cannot be brute-forced from the enumerable
 *                  IPv4 space; a static fallback is used until then)
 */

function crm_db(): PDO {
    static $pdo = null;
    if ($pdo instanceof PDO) { return $pdo; }

    $dir = getenv('CRM_DATA_DIR') ?: '/var/data';
    if (!is_dir($dir)) { @mkdir($dir, 0770, true); }

    $pdo = new PDO('sqlite:' . $dir . '/fabrioza_crm.db');
    $pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
    $pdo->setAttribute(PDO::ATTR_DEFAULT_FETCH_MODE, PDO::FETCH_ASSOC);
    /* FIRST, before any other statement. SQLite's default busy timeout is
       ZERO: two requests writing at the same moment give the loser
       "SQLITE_BUSY: database is locked" with no wait at all. Measured
       2 Dec 2026 - 25 concurrent writes, 11 lost.

       It has to come before journal_mode, and that ordering is the whole
       fix. `PRAGMA journal_mode=WAL` TAKES A WRITE LOCK itself, so with the
       timeout set after it, every concurrent connection raced on the
       journal_mode line and threw inside crm_db() before the timeout it was
       about to set could apply. With the two lines swapped: 25 of 25 stored.

       This protects every writer, not just the error collector - the
       expensive version of this race is a LEAD arriving while the inbox
       importer or a webhook is writing. */
    $pdo->exec('PRAGMA busy_timeout = 5000');
    $pdo->exec('PRAGMA journal_mode=WAL');
    $pdo->exec('PRAGMA foreign_keys=ON');

    $version = (int)$pdo->query('PRAGMA user_version')->fetchColumn();
    if ($version < 1) {
        $pdo->exec("
        CREATE TABLE IF NOT EXISTS leads (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          name TEXT NOT NULL,
          email TEXT NOT NULL,
          company TEXT,
          country TEXT,
          product_type TEXT,
          quantity TEXT,
          message TEXT,
          form_type TEXT,
          source_page TEXT,
          utm_source TEXT,
          utm_medium TEXT,
          utm_campaign TEXT,
          lead_score INTEGER DEFAULT 0,
          status TEXT DEFAULT 'new',
          assigned_to TEXT,
          next_follow_up DATE,
          gdpr_consent BOOLEAN NOT NULL DEFAULT 0,
          gdpr_consent_ts DATETIME,
          ip_hash TEXT
        );
        CREATE TABLE IF NOT EXISTS notes (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          lead_id INTEGER REFERENCES leads(id) ON DELETE CASCADE,
          created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          author TEXT,
          body TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS email_log (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          lead_id INTEGER REFERENCES leads(id) ON DELETE SET NULL,
          sent_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          recipient TEXT,
          subject TEXT,
          status TEXT,
          error TEXT
        );
        CREATE TABLE IF NOT EXISTS audit_log (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          action TEXT NOT NULL,
          lead_id INTEGER,
          actor TEXT,
          created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS rate_limits (
          ip_hash TEXT PRIMARY KEY,
          count INTEGER DEFAULT 1,
          window_start DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX IF NOT EXISTS idx_leads_status  ON leads(status);
        CREATE INDEX IF NOT EXISTS idx_leads_created ON leads(created_at);
        CREATE INDEX IF NOT EXISTS idx_leads_email   ON leads(email);
        CREATE INDEX IF NOT EXISTS idx_notes_lead    ON notes(lead_id);
        CREATE INDEX IF NOT EXISTS idx_email_lead    ON email_log(lead_id);
        ");
        $pdo->exec('PRAGMA user_version = 1');
        $version = 1;
    }
    if ($version < 2) {
        // Phase C: pause flag stops automated follow-up sequences per lead
        //
        // Guarded like the ALTERs in v5-v7, and for a reason this one was
        // missing: the migration block is LAZY and runs on whichever request
        // opens the database first. If several arrive at once on a database
        // that has not migrated yet, they all read the same user_version and
        // all run this - one wins and the rest died on "duplicate column name:
        // sequences_paused", taking the whole request with them. Measured
        // 2 Dec 2026 with 20 parallel requests against a fresh volume.
        // Every other step here is already idempotent (CREATE TABLE IF NOT
        // EXISTS, guarded ALTER), so this was the only crash in the chain.
        try { $pdo->exec('ALTER TABLE leads ADD COLUMN sequences_paused INTEGER DEFAULT 0'); }
        catch (Throwable $e) { /* already present */ }
        $pdo->exec('PRAGMA user_version = 2');
        $version = 2;
    }
    if ($version < 3) {
        // Inbox importer: processed-message dedup
        $pdo->exec('CREATE TABLE IF NOT EXISTS mail_seen (
            message_id TEXT PRIMARY KEY,
            processed_at DATETIME DEFAULT CURRENT_TIMESTAMP)');
        $pdo->exec('PRAGMA user_version = 3');
        $version = 3;
    }
    if ($version < 4) {
        // Lead file attachments. This MUST be a numbered migration, not a line
        // in the v1 block: that block only runs when the database is created,
        // so an existing production DB (already at user_version 3) would never
        // get the table and every lead page would fatal with "no such table".
        $pdo->exec('CREATE TABLE IF NOT EXISTS lead_files (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lead_id INTEGER NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
            uploaded_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            orig_name TEXT NOT NULL,
            stored_name TEXT NOT NULL,
            mime TEXT,
            size_bytes INTEGER)');
        $pdo->exec('CREATE INDEX IF NOT EXISTS idx_files_lead ON lead_files(lead_id)');
        $pdo->exec('PRAGMA user_version = 4');
    }
    if ($version < 5) {
        // Attribution. utm_* existed already; a click id and a referrer did
        // not, so any visit the source did not tag itself was untraceable.
        // landing_page is the FIRST page of the session, which is not
        // source_page - that is the page they finally converted on.
        foreach (['gclid', 'fbclid', 'referrer', 'landing_page'] as $col) {
            try { $pdo->exec("ALTER TABLE leads ADD COLUMN $col TEXT"); }
            catch (Throwable $e) { /* already present */ }
        }
        $pdo->exec('PRAGMA user_version = 5');
        $version = 5;
    }
    if ($version < 6) {
        // What a won lead was worth. The pipeline and reports.php already
        // tracked every STAGE; nothing recorded an AMOUNT, so the reports
        // could say how many deals and never how much money - or which
        // channel brings the money rather than merely the leads.
        // Nullable deliberately: unknown is not zero. The existing rows have
        // no figure and a 0 default would silently drag the average down.
        try { $pdo->exec('ALTER TABLE leads ADD COLUMN order_value REAL'); }
        catch (Throwable $e) { /* already present */ }
        $pdo->exec('PRAGMA user_version = 6');
        $version = 6;
    }
    if ($version < 7) {
        // What the enquiry actually asked for, and which language to answer
        // in. Derived from the customer's own words by lead_interests() /
        // lead_reply_lang() in lib/lead_tags.php - the importer fills both
        // on arrival, and tools/classify-leads.php backfills existing rows.
        //
        // interests is ONE comma-separated column rather than a boolean per
        // question, so a new question costs a line in the vocabulary instead
        // of a migration, and the admin pages render it without knowing what
        // the vocabulary contains.
        //
        // Both nullable: no tags is a real answer (a blank form submission),
        // and an unknown language must not be asserted as English.
        foreach (['interests', 'reply_lang'] as $col) {
            try { $pdo->exec("ALTER TABLE leads ADD COLUMN $col TEXT"); }
            catch (Throwable $e) { /* already present */ }
        }
        $pdo->exec('PRAGMA user_version = 7');
        $version = 7;
    }

    if ($version < 8) {
        // Team Uniform Designer (/team-designer).
        //
        // The DESIGN is stored as parameters, never as the SVG the browser
        // sent. Re-rendering from parameters in admin means no client-supplied
        // markup is ever written into an admin page, which is the whole class
        // of stored-XSS this avoids. It also keeps a design re-renderable if
        // the artwork template changes.
        //
        // One row per player rather than a JSON blob: the print pack and the
        // order sheet both iterate players, and a size summary is a GROUP BY
        // rather than a parse.
        $pdo->exec("
        CREATE TABLE IF NOT EXISTS team_designs (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          lead_id INTEGER REFERENCES leads(id) ON DELETE CASCADE,
          created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          reference TEXT NOT NULL,
          garment TEXT NOT NULL,
          colours TEXT NOT NULL,
          font TEXT,
          text_colour TEXT,
          outline_colour TEXT,
          outline_width INTEGER DEFAULT 0,
          logo_width_cm REAL,
          logo_upload_id INTEGER,
          logo_name TEXT
        );
        CREATE TABLE IF NOT EXISTS team_roster (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          design_id INTEGER REFERENCES team_designs(id) ON DELETE CASCADE,
          position INTEGER NOT NULL,
          player_name TEXT NOT NULL,
          player_number TEXT,
          size TEXT
        );
        CREATE INDEX IF NOT EXISTS idx_designs_lead   ON team_designs(lead_id);
        CREATE UNIQUE INDEX IF NOT EXISTS idx_designs_ref ON team_designs(reference);
        CREATE INDEX IF NOT EXISTS idx_roster_design ON team_roster(design_id);
        ");
        $pdo->exec('PRAGMA user_version = 8');
        $version = 8;
    }

    if ($version < 9) {
        // Popup counters. Aggregated by day and event rather than one row per
        // impression: this fires on most page views, and a raw event log would
        // be the largest table in the database inside a month while answering
        // the same three questions.
        $pdo->exec("
        CREATE TABLE IF NOT EXISTS popup_stats (
          day   TEXT NOT NULL,
          event TEXT NOT NULL,
          n     INTEGER NOT NULL DEFAULT 0,
          PRIMARY KEY (day, event)
        );
        ");
        $pdo->exec('PRAGMA user_version = 9');
        $version = 9;
    }
    if ($version < 10) {
        // Client-side JavaScript errors, reported by assets/error-tracker.js.
        //
        // ONE ROW PER DISTINCT FAULT, not per occurrence. A broken script on
        // a busy page would otherwise write a row per pageview and make this
        // the largest table in the database inside a week - the same reason
        // popup_stats aggregates. `fingerprint` is a hash of the message plus
        // the script and line, so `seen` counts how often it happened and
        // last_seen says whether it is still happening.
        //
        // No raw IP and no user id: ip_hash only, same as leads.
        $pdo->exec("
        CREATE TABLE IF NOT EXISTS client_errors (
          fingerprint TEXT PRIMARY KEY,
          first_seen  DATETIME DEFAULT CURRENT_TIMESTAMP,
          last_seen   DATETIME DEFAULT CURRENT_TIMESTAMP,
          seen        INTEGER NOT NULL DEFAULT 1,
          kind        TEXT,
          message     TEXT NOT NULL,
          source      TEXT,
          line        INTEGER,
          col         INTEGER,
          stack       TEXT,
          page        TEXT,
          user_agent  TEXT,
          ip_hash     TEXT,
          resolved    INTEGER NOT NULL DEFAULT 0
        );
        CREATE INDEX IF NOT EXISTS idx_cerr_last ON client_errors(last_seen);
        CREATE INDEX IF NOT EXISTS idx_cerr_open ON client_errors(resolved, last_seen);
        ");
        $pdo->exec('PRAGMA user_version = 10');
        $version = 10;
    }
    return $pdo;
}

/** SHA-256 of (secret salt | client IP). Raw IPs are never stored (GDPR minimization). */
function crm_ip_hash(): string {
    // CF-Connecting-IP first. Cloudflare sets it to the true client and a
    // visitor cannot pre-seed it, whereas X-Forwarded-For is appended to
    // whatever the visitor sent, so its first entry is caller-controlled and
    // can be used to dodge the rate limit. Falls back to the old behaviour
    // when the header is absent, so this is a no-op until the CDN is live.
    //
    // Taking element [0] is what keeps this correct behind a CDN at all:
    // nginx uses $proxy_add_x_forwarded_for, which APPENDS, so the header
    // arrives as "<client>, <cdn-edge>" and the edge IP varies per request.
    // Hashing the whole string would give the same visitor a different hash
    // on every hit - breaking both the rate limit and the stored lead
    // fingerprint. Do not "simplify" this back to the raw header.
    $ip = $_SERVER['HTTP_CF_CONNECTING_IP']
        ?? $_SERVER['HTTP_X_FORWARDED_FOR']
        ?? $_SERVER['REMOTE_ADDR'] ?? '';
    $ip = trim(explode(',', $ip)[0]);
    $salt = getenv('CRM_IP_SALT') ?: 'fabrioza-crm-fallback-salt';
    return hash('sha256', $salt . '|' . $ip);
}

/**
 * Sliding-window rate limit. Returns true if this request is allowed.
 * Default: 5 requests per ip_hash per hour.
 */
function crm_rate_limit_ok(PDO $db, string $ipHash, int $max = 5, int $windowSec = 3600): bool {
    $row = $db->prepare('SELECT count, window_start FROM rate_limits WHERE ip_hash = ?');
    $row->execute([$ipHash]);
    $r = $row->fetch();
    /* THIS LINE IS LOAD-BEARING, and busy_timeout cannot replace it.
       fetch() takes one row and leaves the cursor open, which keeps a READ
       transaction - and a read snapshot - alive on this connection. The
       UPDATE below then has to upgrade that stale snapshot to a write, and
       SQLite refuses an upgrade IMMEDIATELY (SQLITE_BUSY_SNAPSHOT) rather
       than waiting, because waiting cannot help: the snapshot is already
       out of date. No busy timeout applies to it.
       Measured 2 Dec 2026, 25 concurrent requests: 13 threw "database is
       locked" HERE, on the rate limiter, not on the insert they were for.
       Every public form goes through this function, so the same race can
       drop a LEAD. */
    $row->closeCursor();
    $now = time();
    if (!$r) {
        $db->prepare('INSERT INTO rate_limits (ip_hash, count, window_start) VALUES (?, 1, CURRENT_TIMESTAMP)')
           ->execute([$ipHash]);
        return true;
    }
    $windowStart = strtotime($r['window_start'] . ' UTC');
    if ($now - $windowStart >= $windowSec) {
        $db->prepare('UPDATE rate_limits SET count = 1, window_start = CURRENT_TIMESTAMP WHERE ip_hash = ?')
           ->execute([$ipHash]);
        return true;
    }
    if ((int)$r['count'] >= $max) { return false; }
    $db->prepare('UPDATE rate_limits SET count = count + 1 WHERE ip_hash = ?')->execute([$ipHash]);
    return true;
}

/** Rule-based lead score (see CRM brief). */
function crm_lead_score(array $d): int {
    $score = 0;
    /* The LOW end of the range, not every digit in it.
     *
     * This stripped non-digits from the whole string, so the form's
     * "50-100" became the number 50100 and "100-250" became 100250 -
     * every range landed above the top threshold and scored 20. The three
     * tiers below have therefore never discriminated between any two form
     * submissions since the form has only ever offered ranges.
     *
     * Reading the first number restores what the tiers were written for,
     * and is also the conservative reading: someone who picks "20-50" is
     * promising 20, not 50. */
    // Strip thousands separators BEFORE reading the first number. Without
    // this, "5,000+ pieces" matched the digit 5 and scored zero for quantity,
    // so the single biggest enquiry type on the site ranked BELOW a 300-piece
    // one and never crossed the score >= 35 "hot lead" threshold in
    // admin/index.php. Measured on two real submissions: 300-500 scored 40,
    // 5,000+ scored 20.
    $qstr = str_replace([',', ' '], '', (string)($d['quantity'] ?? ''));
    preg_match('/\d+/', $qstr, $qm);
    $qty = (int)($qm[0] ?? 0);
    // The top tier used to be 100, written when this site sold 20 to 100
    // piece orders. It meant 300 and 10,000 scored identically, so the CRM
    // could not tell a club order from a distributor programme.
    if ($qty >= 5000)    { $score += 35; }
    elseif ($qty >= 1000) { $score += 30; }
    elseif ($qty >= 300) { $score += 25; }
    elseif ($qty >= 100) { $score += 20; }
    elseif ($qty >= 50)  { $score += 15; }
    elseif ($qty >= 20)  { $score += 10; }
    if (trim((string)($d['company'] ?? '')) !== '') { $score += 15; }
    $ft = (string)($d['form_type'] ?? '');
    if ($ft === 'Trial Order') { $score += 10; }
    if ($ft === 'Quote' || $ft === 'Contact Form') { $score += 10; }
    $um = strtolower((string)($d['utm_medium'] ?? ''));
    if ($um === '' || $um === 'organic') { $score += 5; }
    return $score;
}

/** Session bootstrap shared by csrf.php / send-email.php (public forms). */
function crm_session_start(): void {
    if (session_status() === PHP_SESSION_ACTIVE) { return; }
    $secure = (($_SERVER['HTTP_X_FORWARDED_PROTO'] ?? '') === 'https')
        || (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off');
    session_set_cookie_params([
        'lifetime' => 0,
        'path'     => '/',
        'secure'   => $secure,
        'httponly' => true,
        'samesite' => 'Lax',
    ]);
    session_name('FABSESS');
    session_start();
}

/* ======================= anti-spam layer (2026-07-27) ======================= */

/** Append a line to the persistent form log (inside the /var/data volume,
 *  because /var/log inside the container is wiped on every rebuild). */
function crm_file_log(string $line): void {
    $dir = (getenv('CRM_DATA_DIR') ?: '/var/data') . '/logs';
    if (!is_dir($dir)) { @mkdir($dir, 0770, true); }
    @file_put_contents($dir . '/form_submissions.log',
        '[' . gmdate('Y-m-d H:i:s') . ' UTC] ' . $line . "\n", FILE_APPEND | LOCK_EX);
}

/** Last-resort lead dump used only when the DATABASE insert itself failed. */
function crm_failed_lead_dump(array $payload): void {
    $dir = (getenv('CRM_DATA_DIR') ?: '/var/data') . '/logs';
    if (!is_dir($dir)) { @mkdir($dir, 0770, true); }
    $payload['_failed_at'] = gmdate('c');
    @file_put_contents($dir . '/failed_leads.json',
        json_encode($payload, JSON_UNESCAPED_UNICODE) . "\n", FILE_APPEND | LOCK_EX);
}

/** Heuristic bot detection. Returns a short reason string, or null if clean. */
function crm_spam_reason(string $name, string $email, string $message, string $company = ''): ?string {
    // gibberish name: "UuKQdGJNJImxNGUYM" style
    foreach ([['name', $name], ['company', $company]] as [$label, $v]) {
        $letters = preg_replace('/[^A-Za-z]/', '', $v);
        if ($letters !== '') {
            $noVowels = !preg_match('/[aeiouAEIOU]/', $letters);
            if ($noVowels && strlen($letters) >= 7) { return "$label-no-vowels"; }
            if (strlen($v) > 20 && strpos(trim($v), ' ') === false) { return "$label-long-no-space"; }
            // random case flips (UuKQdG...): count transitions between cases
            $flips = 0; $prevUpper = null;
            foreach (str_split($letters) as $c) {
                $u = ctype_upper($c);
                if ($prevUpper !== null && $u !== $prevUpper) { $flips++; }
                $prevUpper = $u;
            }
            if ($flips >= 6 && strpos(trim($v), ' ') === false) { return "$label-random-case"; }
        }
    }
    // message that is only a number ("5631488187")
    if (preg_match('/^\d{4,}$/', trim($message))) { return 'message-only-digits'; }
    // disposable email domains
    $domain = strtolower(substr(strrchr($email, '@') ?: '', 1));
    static $disposable = ['mailinator.com','guerrillamail.com','guerrillamail.info','10minutemail.com',
        'tempmail.com','temp-mail.org','yopmail.com','trashmail.com','sharklasers.com','getnada.com',
        'dispostable.com','maildrop.cc','fakeinbox.com','throwawaymail.com','mohmal.com','emailondeck.com',
        'mintemail.com','tempinbox.com','spamgourmet.com','mytemp.email','burnermail.io','tempmailo.com'];
    if ($domain !== '' && in_array($domain, $disposable, true)) { return 'disposable-email'; }
    return null;
}

/** DNS-level email deliverability check: the domain must have MX (or at
 *  least A/AAAA - some small but legitimate domains receive mail on A). */
function crm_email_domain_ok(string $email): bool {
    $domain = substr(strrchr($email, '@') ?: '', 1);
    if ($domain === '') { return false; }
    if (function_exists('checkdnsrr')) {
        if (checkdnsrr($domain, 'MX')) { return true; }
        if (checkdnsrr($domain, 'A') || checkdnsrr($domain, 'AAAA')) { return true; }
        return false;
    }
    return true; // cannot check - do not block
}

/** reCAPTCHA v3 server verification. Returns true when:
 *  - no secret configured (feature off until keys are added), or
 *  - Google confirms the token with score >= threshold. */
function crm_recaptcha_ok(?string $token, float $threshold = 0.5): bool {
    $secret = getenv('RECAPTCHA_SECRET') ?: '';
    if ($secret === '') { return true; }           // not enabled yet
    if (!$token) { return false; }                 // enabled but no token = bot
    try {
        $ctx = stream_context_create(['http' => [
            'method' => 'POST', 'timeout' => 6,
            'header' => "Content-Type: application/x-www-form-urlencoded\r\n",
            'content' => http_build_query(['secret' => $secret, 'response' => $token]),
        ]]);
        $res = file_get_contents('https://www.google.com/recaptcha/api/siteverify', false, $ctx);
        $j = json_decode((string)$res, true);
        return !empty($j['success']) && (float)($j['score'] ?? 0) >= $threshold;
    } catch (Throwable $e) {
        error_log('FABRIOZA recaptcha verify error: ' . $e->getMessage());
        return true; // verification outage must not block real customers
    }
}

/** Telegram leg of crm_notify(). Silent no-op when unset, but says so in
 *  the log - a channel that was never configured and a channel that failed
 *  look identical from the outside otherwise. */
function crm_notify_telegram(string $text): bool {
    $token = getenv('TELEGRAM_BOT_TOKEN') ?: '';
    $chat  = getenv('TELEGRAM_CHAT_ID') ?: '';
    if ($token === '' || $chat === '') {
        error_log('crm_notify telegram: not_configured');
        return false;
    }
    try {
        $ch = curl_init('https://api.telegram.org/bot' . $token . '/sendMessage');
        curl_setopt_array($ch, [
            CURLOPT_POST => true,
            CURLOPT_POSTFIELDS => http_build_query(['chat_id' => $chat, 'text' => $text]),
            CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 6,
        ]);
        $res  = curl_exec($ch);
        $code = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE);
        $err  = curl_error($ch);
        curl_close($ch);
        if ($code >= 200 && $code < 300) {
            error_log('crm_notify telegram: sent');
            return true;
        }
        error_log('crm_notify telegram: FAILED http=' . $code . ' ' . $err
            . ' ' . substr((string)$res, 0, 200));
        return false;
    } catch (Throwable $e) {
        error_log('crm_notify telegram: EXCEPTION ' . $e->getMessage());
        return false;
    }
}

/** WhatsApp leg of crm_notify().
 *  Meta Cloud API wins when configured; CallMeBot is the simple fallback.
 *  Setup for both is in CRM-HANDOFF.md. Silent no-op when neither is set. */
function crm_notify_whatsapp(string $text): bool {
    $cloudTok = getenv('WHATSAPP_CLOUD_TOKEN') ?: '';
    $cloudId  = getenv('WHATSAPP_CLOUD_PHONE_ID') ?: '';
    $cloudTo  = getenv('WHATSAPP_TO') ?: '';
    $cbPhone  = getenv('WHATSAPP_CALLMEBOT_PHONE') ?: '';
    $cbKey    = getenv('WHATSAPP_CALLMEBOT_APIKEY') ?: '';

    if ($cloudTok !== '' && $cloudId !== '' && $cloudTo !== '') {
        try {
            $ch = curl_init('https://graph.facebook.com/v21.0/' . $cloudId . '/messages');
            curl_setopt_array($ch, [
                CURLOPT_POST => true,
                CURLOPT_HTTPHEADER => [
                    'Authorization: Bearer ' . $cloudTok,
                    'Content-Type: application/json',
                ],
                CURLOPT_POSTFIELDS => json_encode([
                    'messaging_product' => 'whatsapp',
                    'to'   => $cloudTo,
                    'type' => 'text',
                    'text' => ['preview_url' => false, 'body' => $text],
                ]),
                CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 8,
            ]);
            $res  = curl_exec($ch);
            $code = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE);
            $err  = curl_error($ch);
            curl_close($ch);
            if ($code >= 200 && $code < 300) {
                error_log('crm_notify whatsapp(cloud): sent');
                return true;
            }
            error_log('crm_notify whatsapp(cloud): FAILED http=' . $code . ' ' . $err
                . ' ' . substr((string)$res, 0, 200));
            // fall through to CallMeBot if it is configured
        } catch (Throwable $e) {
            error_log('crm_notify whatsapp(cloud): EXCEPTION ' . $e->getMessage());
        }
    }

    if ($cbPhone !== '' && $cbKey !== '') {
        try {
            $url = 'https://api.callmebot.com/whatsapp.php?' . http_build_query([
                'phone'  => $cbPhone,
                'text'   => $text,
                'apikey' => $cbKey,
            ]);
            $ch = curl_init($url);
            curl_setopt_array($ch, [
                CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 12,
            ]);
            $res  = curl_exec($ch);
            $code = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE);
            $err  = curl_error($ch);
            curl_close($ch);
            if ($code >= 200 && $code < 300) {
                error_log('crm_notify whatsapp(callmebot): sent');
                return true;
            }
            error_log('crm_notify whatsapp(callmebot): FAILED http=' . $code . ' ' . $err
                . ' ' . substr((string)$res, 0, 200));
            return false;
        } catch (Throwable $e) {
            error_log('crm_notify whatsapp(callmebot): EXCEPTION ' . $e->getMessage());
            return false;
        }
    }

    error_log('crm_notify whatsapp: not_configured');
    return false;
}

/** Push a new-lead alert to every configured channel.
 *  Each leg is independent - one failing never stops the other.
 *
 *  $waText, when given, is what the WhatsApp leg sends instead of $text.
 *  It exists because CallMeBot is a third-party relay that takes the
 *  message in a URL QUERY STRING: anything passed there lands in another
 *  company's request logs. Callers put the customer's name, company and
 *  email in $text for Telegram, and keep them out of $waText. */
function crm_notify(string $text, ?string $waText = null): void {
    $tg = crm_notify_telegram($text);
    $wa = crm_notify_whatsapp($waText ?? $text);
    if (!$tg && !$wa) {
        error_log('crm_notify: NO CHANNEL DELIVERED this lead alert');
    }
}
