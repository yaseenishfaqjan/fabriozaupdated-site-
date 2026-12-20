<?php /* Rendered by index.php. $signedIn, $err, $csrf, $countries, $token,
         $visitorName, $hasMedia, $db are in scope. */
function pfe($v): string { return htmlspecialchars((string)$v, ENT_QUOTES, 'UTF-8'); }
$first = trim(explode(' ', $visitorName)[0] ?? '');
$WA = 'https://wa.me/923124815601?text=Hi%20FABRIOZA%2C%20I%20have%20seen%20the%20portfolio.';
?><!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow, noarchive, noimageindex">
<title><?= $signedIn ? 'FABRIOZA Portfolio' : 'Portfolio Access | FABRIOZA' ?></title>
<link rel="icon" href="/favicon.ico">
<style>
*{box-sizing:border-box}
body{margin:0;font:400 15px/1.6 Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
  color:#0A0A0A;background:#F7F7F5;-webkit-font-smoothing:antialiased}
a{color:#4A7C59}
.pf-wrap{max-width:1180px;margin:0 auto;padding:0 max(16px,env(safe-area-inset-left)) 0 max(16px,env(safe-area-inset-right))}

/* ---- gate ---- */
.pf-gate{min-height:100dvh;display:grid;place-items:center;padding:32px 16px;
  background:linear-gradient(160deg,#0A0A0A 0%,#15211a 100%)}
.pf-card{width:100%;max-width:460px;background:#fff;border-radius:14px;padding:30px 28px;
  box-shadow:0 24px 60px rgba(0,0,0,.35)}
.pf-card h1{font-size:21px;margin:14px 0 6px;letter-spacing:-.01em}
.pf-card .lede{margin:0 0 20px;color:#555;font-size:13.5px}
.pf-logo{height:30px;width:auto;display:block}
.pf-f{margin-bottom:13px}
.pf-f label{display:block;font-size:12px;font-weight:600;margin-bottom:5px;color:#333}
.pf-f input,.pf-f select{width:100%;padding:11px 12px;border:1px solid #D7D7D2;border-radius:7px;
  font:inherit;font-size:14px;background:#fff;color:#0A0A0A;
  /* A select pads differently from an input and came out 43px - one pixel
     under the 44px tap target. Measured at 390px, 17 Dec 2026. */
  min-height:44px}
.pf-f input:focus,.pf-f select:focus{outline:2px solid #4A7C59;outline-offset:1px;border-color:#4A7C59}
.pf-opt{font-weight:400;color:#888}
.pf-btn{width:100%;padding:13px;border:0;border-radius:7px;background:#4A7C59;color:#fff;
  font:600 15px/1 inherit;cursor:pointer;min-height:46px}
.pf-btn:hover{background:#3D6B52}
.pf-btn:focus-visible{outline:2px solid #0A0A0A;outline-offset:2px}
.pf-err{background:#FEF2F2;border:1px solid #FECACA;color:#991B1B;padding:10px 12px;
  border-radius:7px;font-size:13px;margin-bottom:15px}
.pf-note{margin:16px 0 0;font-size:11.5px;color:#888;line-height:1.5}
.pf-hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}

/* ---- signed in ---- */
.pf-top{background:#0A0A0A;color:#fff;position:sticky;top:0;z-index:50}
.pf-top__in{display:flex;align-items:center;gap:14px;justify-content:space-between;
  min-height:62px;padding-block:10px;flex-wrap:wrap}
.pf-hi{font-size:13px;color:#C9C9C9}
.pf-acts{display:flex;gap:8px;flex-wrap:wrap}
.pf-acts a{display:inline-flex;align-items:center;min-height:44px;padding:0 14px;border-radius:6px;
  font-size:13px;font-weight:600;text-decoration:none}
.pf-a1{background:#4A7C59;color:#fff}
.pf-a2{background:#25D366;color:#06301a}
.pf-a3{background:rgba(255,255,255,.12);color:#fff}
.pf-strip{background:#EEF3EF;border-bottom:1px solid #DCE6DE;font-size:12.5px;color:#2D4A38}
.pf-strip ul{display:flex;flex-wrap:wrap;gap:8px 18px;list-style:none;margin:0;padding:11px 0}
.pf-strip li{display:flex;align-items:center;gap:6px}
.pf-strip li:before{content:"";width:5px;height:5px;border-radius:50%;background:#4A7C59}
.pf-sec{padding:34px 0}
.pf-sec h2{font-size:19px;margin:0 0 8px}
.pf-sec p{margin:0 0 18px;color:#555;font-size:14px;max-width:70ch}
.pf-steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;list-style:none;padding:0;margin:0}
.pf-steps li{background:#fff;border:1px solid #E6E6E2;border-radius:10px;padding:16px 18px}
.pf-steps b{display:block;font-size:12px;color:#4A7C59;margin-bottom:4px}
.pf-empty{background:#fff;border:1px dashed #C9D3CC;border-radius:12px;padding:30px;text-align:center;color:#555}
.pf-filters{position:sticky;top:0;z-index:40;background:#F7F7F5;border-bottom:1px solid #E6E6E2;
  margin:0 -16px 20px;padding:10px 16px;overflow-x:auto;-webkit-overflow-scrolling:touch}
.pf-filters ul{display:flex;gap:8px;list-style:none;margin:0;padding:0;width:max-content}
.pf-chip{display:inline-flex;align-items:center;min-height:44px;padding:0 14px;border-radius:999px;
  border:1px solid #D7D7D2;background:#fff;color:#333;font:600 13px/1 inherit;cursor:pointer;white-space:nowrap}
.pf-chip[aria-pressed="true"]{background:#4A7C59;border-color:#4A7C59;color:#fff}
.pf-cat{margin-bottom:34px;scroll-margin-top:64px}
.pf-chip--sub{padding-left:22px;position:relative}
.pf-chip--sub::before{content:"";position:absolute;left:11px;top:50%;width:5px;height:5px;margin-top:-2.5px;border-radius:50%;background:#B8B8B8}
.pf-parent{margin:0 0 2px;font-size:11.5px;letter-spacing:.07em;text-transform:uppercase;color:#8A8A8A}
.pf-cat h3{font-size:16px;margin:0 0 3px}
.pf-cat .blurb{margin:0 0 12px;color:#666;font-size:13.5px}
.pf-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px}
.pf-more{margin-top:12px;min-height:44px;padding:0 18px;border:1px solid #C9D3CC;border-radius:999px;
  background:#fff;color:#2D4A38;font:600 13.5px/1 inherit;cursor:pointer}
.pf-more:hover{background:#EEF3EF}
.pf-more[disabled]{opacity:.6;cursor:default}
.pf-more:focus-visible{outline:2px solid #4A7C59;outline-offset:2px}
.pf-tile{position:relative;margin:0;border:0;padding:0;background:#EDEDEA;border-radius:10px;
  overflow:hidden;aspect-ratio:4/5;cursor:zoom-in}
.pf-tile img,.pf-tile video{width:100%;height:100%;object-fit:cover;display:block}
.pf-tile:focus-visible{outline:3px solid #4A7C59;outline-offset:2px}
.pf-play{position:absolute;inset:auto 8px 8px auto;background:rgba(10,10,10,.72);color:#fff;
  border-radius:6px;padding:3px 7px;font-size:11px;font-weight:600;pointer-events:none}
.pf-lb{position:fixed;inset:0;z-index:100;background:rgba(10,10,10,.94);display:grid;place-items:center;padding:16px}
.pf-lb[hidden]{display:none}
.pf-lb img,.pf-lb video{max-width:100%;max-height:86dvh;object-fit:contain;border-radius:6px}
.pf-lb__x{position:absolute;top:max(10px,env(safe-area-inset-top,0px));right:12px;width:44px;height:44px;
  border:0;border-radius:50%;background:rgba(255,255,255,.14);color:#fff;font-size:22px;cursor:pointer}
.pf-fab{position:fixed;right:max(16px,env(safe-area-inset-right));bottom:max(16px,env(safe-area-inset-bottom));
  width:54px;height:54px;border-radius:50%;background:#25D366;display:grid;place-items:center;
  box-shadow:0 8px 22px rgba(0,0,0,.25);z-index:60}
@media(max-width:640px){.pf-top__in{min-height:0}.pf-hi{width:100%}}
</style>
</head>
<body>
<?php if (!$signedIn): ?>
<main class="pf-gate">
  <div class="pf-card">
    <img src="/images/fabrioza-logo-sm.jpg" alt="FABRIOZA" class="pf-logo" width="90" height="30">
    <h1><?= $token ? 'Welcome — your private portfolio' : 'Portfolio access' ?></h1>
    <p class="lede"><?= $token
      ? 'This link was prepared for you. Tell us who is viewing and the portfolio opens.'
      : 'Our full manufacturing portfolio is private. Enter your details and the access password.' ?></p>

    <?php if ($err !== ''): ?><p class="pf-err" role="alert"><?= pfe($err) ?></p><?php endif; ?>

    <form method="post" novalidate>
      <input type="hidden" name="csrf" value="<?= pfe($csrf) ?>">
      <div class="pf-hp" aria-hidden="true">
        <label for="website">Website</label>
        <input type="text" id="website" name="website" tabindex="-1" autocomplete="off">
      </div>

      <div class="pf-f"><label for="pf-name">Full name</label>
        <input id="pf-name" name="name" required autocomplete="name"
               value="<?= pfe($_POST['name'] ?? '') ?>"></div>

      <div class="pf-f"><label for="pf-email">Email</label>
        <input id="pf-email" name="email" type="email" required autocomplete="email"
               value="<?= pfe($_POST['email'] ?? '') ?>"></div>

      <div class="pf-f"><label for="pf-company">Company or brand name <span class="pf-opt">(optional)</span></label>
        <input id="pf-company" name="company" autocomplete="organization"
               value="<?= pfe($_POST['company'] ?? '') ?>"></div>

      <div class="pf-f"><label for="pf-country">Country</label>
        <select id="pf-country" name="country" required>
          <option value="">Select country</option>
          <?php foreach ($countries as $c): ?>
            <option value="<?= pfe($c) ?>"<?= (($_POST['country'] ?? '') === $c) ? ' selected' : '' ?>><?= pfe($c) ?></option>
          <?php endforeach; ?>
        </select></div>

      <div class="pf-f"><label for="pf-wa">WhatsApp number <span class="pf-opt">(optional)</span></label>
        <input id="pf-wa" name="whatsapp" type="tel" autocomplete="tel"
               value="<?= pfe($_POST['whatsapp'] ?? '') ?>"></div>

      <?php if (!$token): ?>
      <div class="pf-f"><label for="pf-pass">Access password</label>
        <input id="pf-pass" name="password" type="password" required autocomplete="current-password"></div>
      <?php endif; ?>

      <button class="pf-btn" type="submit"><?= $token ? 'Open the portfolio' : 'View the portfolio' ?></button>
    </form>

    <p class="pf-note">Your details are used to follow up on your enquiry and are not shared.
      Do not have the password? Email <a href="mailto:info@fabrioza.com">info@fabrioza.com</a>.</p>
  </div>
</main>

<?php else: ?>
<header class="pf-top">
  <div class="pf-wrap pf-top__in">
    <img src="/images/fabrioza-logo-sm.jpg" alt="FABRIOZA" class="pf-logo" width="90" height="30">
    <?php if ($first !== ''): ?><span class="pf-hi">Welcome, <?= pfe($first) ?></span><?php endif; ?>
    <nav class="pf-acts" aria-label="Portfolio actions">
      <a class="pf-a1" href="/#contact" data-pf="quote_click">Get a free quote</a>
      <a class="pf-a2" href="<?= pfe($WA) ?>" data-pf="whatsapp_click" rel="noopener">WhatsApp</a>
      <a class="pf-a3" href="/portfolio/FABRIOZA_Portfolio_Overview.pdf" data-pf="pdf_download">Download PDF</a>
    </nav>
  </div>
</header>

<div class="pf-strip"><div class="pf-wrap"><ul>
  <li>50,000+ pieces a month</li><li>Samples in 4 days</li><li>Bulk in 7 days</li>
  <li>Low MOQ</li><li>DDP door-to-door to the USA, UK, EU, Australia, Canada and the Middle East</li>
</ul></div></div>

<main class="pf-wrap">
  <section class="pf-sec">
    <h2>Our work</h2>
    <?php if (!$hasMedia): ?>
      <div class="pf-empty">
        <p style="margin:0 0 6px;font-weight:600;color:#0A0A0A">The gallery is being prepared.</p>
        <p style="margin:0">Your access is active. The categories appear here as soon as the
        media is published. In the meantime, send us your design and we will quote within 24 hours.</p>
      </div>
    <?php else: ?>
      <?php if (count($categories) > 1): ?>
      <nav class="pf-filters" aria-label="Filter by category">
        <ul>
          <li><button class="pf-chip" type="button" data-filter="all" aria-pressed="true">All</button></li>
          <?php foreach ($categories as $c): ?>
            <li><button class="pf-chip<?= ($c['parent'] ?? '') !== '' ? ' pf-chip--sub' : '' ?>" type="button" data-filter="<?= pfe($c['slug']) ?>" aria-pressed="false"<?= ($c['parent'] ?? '') !== '' ? ' title="' . pfe($c['parent'] . ' - ' . $c['title']) . '" aria-label="' . pfe($c['parent'] . ', ' . $c['title']) . '"' : '' ?>><?= pfe($c['title']) ?></button></li>
          <?php endforeach; ?>
        </ul>
      </nav>
      <?php endif; ?>
      <?php foreach ($categories as $c): ?>
        <section class="pf-cat" id="cat-<?= pfe($c['slug']) ?>" data-cat="<?= pfe($c['slug']) ?>">
          <?php if (($c['parent'] ?? '') !== ''): ?>
            <p class="pf-parent"><?= pfe($c['parent']) ?></p>
          <?php endif; ?>
          <h3><?= pfe($c['title']) ?></h3>
          <?php if ($c['blurb'] !== ''): ?><p class="blurb"><?= pfe($c['blurb']) ?></p><?php endif; ?>
          <div class="pf-grid">
            <?php foreach ($c['items'] as $it) { echo pf_tile_html($it, $c['title'], $c['slug']); } ?>
          </div>
          <?php if ((int)($c['total'] ?? 0) > count($c['items'])): ?>
            <button class="pf-more" type="button"
                    data-cat="<?= pfe($c['slug']) ?>"
                    data-from="<?= count($c['items']) ?>"
                    data-total="<?= (int)$c['total'] ?>">Show all <?= (int)$c['total'] ?></button>
          <?php endif; ?>
        </section>
      <?php endforeach; ?>
      <div class="pf-lb" id="pf-lb" hidden role="dialog" aria-modal="true" aria-label="Enlarged image">
        <button class="pf-lb__x" type="button" aria-label="Close">&times;</button>
        <div id="pf-lb-body"></div>
      </div>
    <?php endif; ?>
  </section>

  <section class="pf-sec">
    <h2>How it works</h2>
    <p>Four steps from your design to delivered goods.</p>
    <ol class="pf-steps">
      <li><b>Step 1</b>Send your design, sketch or tech pack.</li>
      <li><b>Step 2</b>Sample produced in 4 days.</li>
      <li><b>Step 3</b>Approve it from photos and video.</li>
      <li><b>Step 4</b>Bulk in 7 days, delivered DDP.</li>
    </ol>
  </section>

  <section class="pf-sec">
    <h2>Start your project</h2>
    <p>Tell us the product, the quantity and your deadline. We reply within 24 hours.</p>
    <p><a class="pf-btn" style="display:inline-flex;align-items:center;justify-content:center;width:auto;padding:13px 26px;text-decoration:none"
          href="/#contact" data-pf="quote_click">Get a free quote</a></p>
  </section>
</main>

<a class="pf-fab" href="<?= pfe($WA) ?>" aria-label="Message FABRIOZA on WhatsApp"
   data-pf="whatsapp_click" rel="noopener">
  <svg width="27" height="27" viewBox="0 0 24 24" fill="#06301a" aria-hidden="true"><path d="M12.04 2c-5.46 0-9.9 4.44-9.9 9.9 0 1.75.46 3.45 1.32 4.95L2 22l5.3-1.39a9.86 9.86 0 0 0 4.74 1.21h.01c5.46 0 9.9-4.44 9.9-9.9 0-2.65-1.03-5.14-2.9-7.01A9.82 9.82 0 0 0 12.04 2m0 1.67c2.2 0 4.27.86 5.83 2.42a8.2 8.2 0 0 1 2.41 5.82c0 4.54-3.7 8.23-8.24 8.23-1.48 0-2.93-.4-4.2-1.15l-.3-.18-3.12.82.83-3.04-.2-.31a8.18 8.18 0 0 1-1.26-4.38c0-4.54 3.7-8.23 8.25-8.23M8.53 7.33c-.16 0-.43.06-.65.3-.23.24-.86.84-.86 2.07 0 1.22.89 2.4 1 2.57.13.16 1.72 2.75 4.23 3.74 2.09.82 2.52.66 2.97.62.46-.04 1.46-.6 1.67-1.18.2-.58.2-1.07.14-1.18-.06-.1-.22-.16-.46-.28-.25-.12-1.47-.72-1.69-.81-.22-.08-.39-.12-.55.12-.17.25-.64.81-.78.97-.14.17-.29.19-.53.07-.25-.13-1.06-.39-2-1.23-.74-.66-1.24-1.47-1.38-1.72-.14-.24-.02-.37.1-.5.11-.1.24-.28.37-.42.12-.14.17-.24.25-.4.08-.17.04-.31-.02-.43-.06-.12-.56-1.35-.76-1.84-.2-.48-.4-.42-.55-.42z"/></svg>
</a>

<script>
/* Activity is recorded server-side; GA4 gets the same event names. */
function track(event, detail) {
  if (window.gtag) { gtag('event', 'portfolio_' + event, detail ? { item: detail } : undefined); }
  try {
    navigator.sendBeacon('/api/portfolio-track.php',
      new Blob([JSON.stringify({ event: event, detail: detail || '' })],
               { type: 'application/json' }));
  } catch (_) {}
}
document.addEventListener('click', function (e) {
  var el = e.target.closest('[data-pf]');
  if (el) { track(el.getAttribute('data-pf'), ''); }
}, { passive: true });
if (window.gtag) { gtag('event', 'portfolio_access'); }

/* ---- category filter ---- */
var chips = document.querySelectorAll('.pf-chip');
chips.forEach(function (chip) {
  chip.addEventListener('click', function () {
    var want = chip.getAttribute('data-filter');
    chips.forEach(function (c) { c.setAttribute('aria-pressed', String(c === chip)); });
    document.querySelectorAll('.pf-cat').forEach(function (sec) {
      sec.hidden = (want !== 'all' && sec.getAttribute('data-cat') !== want);
    });
    if (want !== 'all') { track('category_view', want); }
  });
});

/* ---- lightbox ---- */
var lb = document.getElementById('pf-lb');
var lbBody = document.getElementById('pf-lb-body');
function closeLb() {
  if (!lb) { return; }
  lb.hidden = true;
  lbBody.innerHTML = '';          /* stops a playing video */
  document.body.style.overflow = '';
}
/* DELEGATED, not one listener per tile. The tiles added by "Show all" do not
   exist when this runs, so binding each tile up front left every appended tile
   dead - the page looked perfect until a section was expanded. */
document.addEventListener('click', function (e) {
  var tile = e.target && e.target.closest ? e.target.closest('.pf-tile') : null;
  if (!tile || !lb) { return; }
  var url = tile.getAttribute('data-full');
  var el;
  if (tile.getAttribute('data-video') === '1') {
    el = document.createElement('video');
    el.src = url; el.controls = true; el.autoplay = true; el.playsInline = true;
  } else {
    el = document.createElement('img');
    el.src = url; el.alt = tile.querySelector('img') ? tile.querySelector('img').alt : '';
  }
  lbBody.appendChild(el);
  lb.hidden = false;
  document.body.style.overflow = 'hidden';
  track('media_open', tile.getAttribute('data-cat'));
});

/* ---- show all of a section ---- */
document.querySelectorAll('.pf-more').forEach(function (btn) {
  btn.addEventListener('click', function () {
    var cat = btn.getAttribute('data-cat');
    var from = btn.getAttribute('data-from');
    var grid = document.querySelector('.pf-cat[data-cat="' + cat + '"] .pf-grid');
    if (!grid) { return; }
    btn.disabled = true;
    btn.textContent = 'Loading\u2026';
    fetch('/api/portfolio-section.php?cat=' + encodeURIComponent(cat) +
          '&from=' + encodeURIComponent(from), { credentials: 'same-origin' })
      .then(function (r) { return r.ok ? r.json() : Promise.reject(r.status); })
      .then(function (d) {
        if (!d.ok || !d.html) { throw 0; }
        grid.insertAdjacentHTML('beforeend', d.html);
        btn.remove();                      /* nothing left to show */
      })
      .catch(function () {
        /* Say so rather than leaving a dead button. The session may simply
           have expired, in which case reloading puts them back at the gate. */
        btn.disabled = false;
        btn.textContent = 'Could not load - tap to retry';
      });
  });
});

if (lb) {
  lb.addEventListener('click', function (e) {
    if (e.target === lb || e.target.classList.contains('pf-lb__x')) { closeLb(); }
  });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') { closeLb(); } });
}
</script>
<?php endif; ?>
</body>
</html>
