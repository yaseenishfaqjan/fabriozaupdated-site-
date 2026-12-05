# -*- coding: utf-8 -*-
"""Build a STATIC homepage from the rendered React output.

    python -I tools/build-static-homepage.py            # -> dist/index-static-preview.html
    python -I tools/build-static-homepage.py --apply    # -> dist/index.html  (STEP 2 ONLY)

WHY. The homepage is the only one of 156 pages still rendered by React, and
the React SOURCE DOES NOT EXIST - dist/ is a built payload, 0 .tsx tracked.
Measured consequences, all on the live site:

  * a crawler is handed 408 readable words and 41 internal links; after the
    bundle runs there are 3029 words and 65 links. 2621 words exist only in
    the browser. /custom-t-shirts, a static page, serves 1553 words outright.
  * someone had to hand-write a fake hero into index.html because Bing
    reported no <h1>. That patch is still there. It is this problem, treated
    one symptom at a time.
  * nothing in the page body can be edited: hero, card order, the nav. The
    category mega-menu that reached the other 155 pages cannot reach this one.

HOW. The rendered DOM is captured from a local copy of the real page (see
scratchpad/static-home/capture_server.py - the browser POSTs its own
document back to disk, because 300 KB of DOM should not travel through an
agent's context) and spliced into the existing index.html in place of the
React root's contents. The app's own CSS bundle is KEPT, so every Tailwind
class in that markup still resolves and the page looks identical.

WHAT IS REBUILT IN PLAIN JS (dist/assets/home-static.js): the cost
calculator, the two forms, the cookie banner, the chat panel, the scroll
progress bar, the sticky bottom bar and anchor scrolling.

THE CALCULATOR AND CHAT COPY ARE EXTRACTED FROM THE BUNDLE BY THIS SCRIPT,
never retyped. Those are prices and customer-facing sentences; a transcription
slip would be invisible and would ship. If the extraction fails, this script
exits rather than guessing.

WHAT IS DROPPED ON PURPOSE:
  * the React <nav>. The homepage gets the same .fz-nav bar as every other
    page, which is the whole point - 61 category links instead of 8, and one
    nav source for the site.
  * the runtime JSON-LD App.tsx injects. It already ships
    type="application/ld+json-disabled" (inert, disabled deliberately after a
    GSC failure) and it carries telephone "+1-404-555-0192" - a reserved
    fictional 555 number - while the real head schema has +92-312-4815601.
    Carrying it forward would be carrying a fake phone number into a static
    file where someone might later "fix" the type attribute.
  * the .fab-mq marquee, which sits inside <main> only because
    fab-marquee.js moves it there at runtime. It stays owned by
    build-marquee.py, after the root, exactly as on the live page.
"""
import html
import io
import pathlib
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / 'dist'
APPLY = '--apply' in sys.argv

SRC = DIST / 'index.html'
BUNDLE = next(DIST.glob('assets/index-*.js'))
CAPTURE = pathlib.Path(sys.argv[sys.argv.index('--capture') + 1]) \
    if '--capture' in sys.argv else None
CHAT_PANEL = pathlib.Path(sys.argv[sys.argv.index('--chat-panel') + 1]) \
    if '--chat-panel' in sys.argv else None
OUT = SRC if APPLY else DIST / 'index-static-preview.html'
VER = '20261202'


HOMEPAGE_DEAD_LINKS = [
    ('/blog/clothing-manufacturing-costs-breakdown-2026',
     '/blog/clothing-manufacturing-costs-guide'),
    ('/blog/oem-vs-odm-vs-private-label',
     '/blog/oem-odm-clothing-manufacturer'),
]


GUIDE_CARD_CLAIMS = [
    ('A 12-page PDF with real factory-direct prices for 60+ products, MOQ breakdowns, volume discount tiers, and shipping cost estimates to major markets.',
     'A 12-page PDF with our real factory-direct prices at eight quantity tiers, the minimums behind them, sampling costs, lead times and the landed-cost maths.'),
    ('Complete price list for 60+ products',
     'Every core product priced, 8 quantity tiers each'),
    ('MOQ and volume discount calculator',
     'Minimums and the fixed volume discount ladder'),
    ('Shipping cost estimates (USA, UK, EU, AU)',
     'Freight, duty and landed cost, with worked examples'),
    ('Decoration pricing (print, embroidery, sublimation)',
     'What decoration is included: print, embroidery, sublimation'),
]


def js_string(s):
    """A JS string literal. Written with chr() rather than escapes:
    this file is edited through shell heredocs, which eat one layer of
    backslashes, and the first version of this very function shipped a
    real newline where it meant to write an escape."""
    bs, q, nl, cr = chr(92), chr(34), chr(10), chr(13)
    s = s.replace(bs, bs + bs).replace(q, bs + q)
    s = s.replace(nl, bs + "n").replace(cr, bs + "r")
    return q + s + q


def die(msg):
    sys.exit('FATAL: ' + msg)


# ------------------------------------------------- extract from the bundle
def extract_from_bundle():
    """Prices and customer-facing copy, read out of the shipped bundle.

    Never retyped. A wrong price or a mangled dash in a canned reply would
    ship silently and look deliberate.
    """
    b = BUNDLE.read_text(encoding='utf-8', errors='replace')

    def balanced(start):
        d = 0
        for k in range(start, len(b)):
            if b[k] == '{':
                d += 1
            elif b[k] == '}':
                d -= 1
                if d == 0:
                    return b[start:k + 1]
        die('unbalanced object in bundle at %d' % start)

    out = {}
    # ROICalculator: four tables defined back to back, then the discount fn.
    m = re.search(r'\{"T-Shirt":\d', b)
    if not m:
        die('calculator BASE table not found in the bundle')
    out['base'] = balanced(m.start())
    m2 = re.search(r'\{Cotton:[\d.]', b)
    if not m2:
        die('calculator FABRIC table not found')
    out['fabric'] = balanced(m2.start())
    m3 = re.search(r'\{None:[\d.]+,"Screen Print"', b)
    if not m3:
        die('calculator METHOD table not found')
    out['method'] = balanced(m3.start())
    m4 = re.search(r'=(\w+)=>\w+<100\?0:\w+<250\?\.1:\w+<500\?\.2:'
                   r'\w+<1e3\?\.3:\.4', b)
    if not m4:
        die('calculator discount function not found - do NOT guess the tiers')
    out['disc'] = 'q=>q<100?0:q<250?.1:q<500?.2:q<1000?.3:.4'

    # The calculator's opening selections, read from its useState calls.
    # Needed because the serialized DOM has no `selected` attribute at all -
    # see fix_selects.py / the note in apply_calc_defaults below.
    m5 = re.search(r'useState\("([^"]+)"\),\[\w+,\w+\]=\w+\.useState\((\d+)\),'
                   r'\[\w+,\w+\]=\w+\.useState\("([^"]+)"\),'
                   r'\[\w+,\w+\]=\w+\.useState\("([^"]+)"\)', b)
    if not m5:
        die('calculator useState defaults not found - do NOT fall back to '
            'the first option of each select, that prices the wrong garment')
    out['defaults'] = {'product': m5.group(1), 'qty': m5.group(2),
                       'fabric': m5.group(3), 'method': m5.group(4)}

    # LiveChat canned replies.
    m5 = re.search(r'=\{"get a quote":"', b)
    if not m5:
        die('chat reply table not found')
    out['chat'] = balanced(m5.start() + 1)
    m6 = re.search(r'"(Thanks for your message![^"]*)"', b)
    if not m6:
        die('chat fallback reply not found')
    out['chat_fallback'] = m6.group(1)

    # The chat's lead-capture step: the sentence that asks for an email once
    # the visitor has exchanged four messages, and the one that acknowledges
    # it. Extracted for the same reason as the replies above - both are
    # customer-facing. "Chat Lead Capture" has 2 real leads on file (last
    # 1 Sep 2026), so dropping this step would have removed a working lead
    # path silently.
    m7 = re.search(r'"(To ensure our specialist[^"]*)"', b)
    if not m7:
        die('chat email-ask copy not found - do NOT retype it')
    out['chat_email_ask'] = m7.group(1)
    m8 = re.search(r'"(Thank you! We\'ve received your email[^"]*)"', b)
    if not m8:
        die('chat email thank-you copy not found - do NOT retype it')
    out['chat_email_thanks'] = m8.group(1)
    return out


# ------------------------------------------------------------ nav header
def nav_header():
    """The shared .fz-nav bar, taken from a page that already has it.

    Not re-implemented here: build-nav.py is the one source for this markup
    across 156 pages, and a second copy is exactly the drift that file was
    written to end.

    IT IS A PLACEHOLDER, AND build-nav.py --apply MUST BE RUN AFTER THIS
    SCRIPT. A donor page carries its own section state: /about sits under
    Services, so its bar has data-section="current" on the Services
    trigger, and copying it marks the HOMEPAGE as being inside Services.
    build-nav.py builds the bar for the page it is writing and gets that
    right (measured 2 Dec 2026: the only difference between the two, 23
    bytes). This function exists so the built page is never nav-less, not
    so the nav can be left as it writes it.
    """
    donor = DIST / 'about' / 'index.html'
    h = donor.read_text(encoding='utf-8')
    m = re.search(r'(?s)<header class="fz-nav">.*?</header>', h)
    if not m:
        die('no .fz-nav header in the donor page - run build-nav.py first')
    hdr = m.group(0)
    # the CTA carries per-page attribution; rebuild it for "/"
    hdr = hdr.replace('/?from=/about#contact', '/?from=/#contact')
    hdr = hdr.replace(' aria-current="page"', '')
    if '/?from=/#contact' not in hdr:
        die('could not rewrite the nav CTA for the homepage')
    return hdr


# --------------------------------------------------------- clean capture
DEFAULTS = None


def clean_capture(html):
    """Turn the captured DOM into markup fit to ship."""
    notes = []
    before = len(html)

    n = len(re.findall(r'\scode-path="[^"]*"', html))
    html = re.sub(r'\scode-path="[^"]*"', '', html)
    notes.append('stripped %d code-path dev attributes' % n)

    # the inert runtime JSON-LD, with its fictional 555 phone number
    m = re.search(r'(?s)<script[^>]*ld\+json-disabled[^>]*>.*?</script>', html)
    if m:
        if '555-0192' not in m.group(0):
            die('the disabled JSON-LD no longer matches what was audited - '
                're-check it before dropping it')
        html = html[:m.start()] + html[m.end():]
        notes.append('dropped the inert runtime JSON-LD (fictional 555 phone)')

    # the React nav -> replaced by the shared bar
    m = re.search(r'(?s)<nav class="fixed top-0 left-0 w-full z-50.*?</nav>',
                  html)
    if not m:
        die('React <nav> not found in the capture - refusing to ship two navs')
    html = html[:m.start()] + html[m.end():]
    notes.append('removed the React nav (8 links) for the shared bar (61)')

    # the marquee is moved into <main> at runtime; it stays owned by
    # build-marquee.py, after the root.
    m = re.search(r'(?s)<div class="fab-mq".*?</div></div></div>', html)
    if m:
        html = html[:m.start()] + html[m.end():]
        notes.append('removed the runtime-moved marquee (build-marquee.py owns it)')

    # hooks for home-static.js, so the JS reads as intent not as selectors
    subs = [
        (r'<div class="fixed top-0 left-0 w-full h-1 z-\[60\][^"]*">'
         r'<div class="h-full bg-fabrioza-green[^"]*"',
         lambda s: s.replace('<div class="h-full', '<div data-fab="progress" class="h-full'),
         'scroll progress'),
    ]
    for pat, fn, label in subs:
        m = re.search(pat, html)
        if m:
            html = html[:m.start()] + fn(m.group(0)) + html[m.end():]
            notes.append('hooked %s' % label)

    def hook(pattern, attr, label, required=True):
        nonlocal html
        m = re.search(pattern, html)
        if not m:
            if required:
                die('could not hook %s - the capture does not match' % label)
            return
        ins = m.end(1)
        html = html[:ins] + ' ' + attr + html[ins:]
        notes.append('hooked %s' % label)

    hook(r'(<div) class="fixed bottom-20 sm:bottom-4', 'data-fab="cookie"',
         'cookie banner')
    hook(r'(<div) class="fixed bottom-0 left-0 right-0 z-50 bg-ink-black',
         'data-fab="stickybar"', 'sticky bottom bar')
    hook(r'(<section)[^>]*id="calculator"', 'data-fab="calc"', 'calculator')

    # ---- the pricing-guide card's own date ----
    # The card advertises the PDF that tools/build-pricing-guide.py produces.
    # It said "Updated July 2026" while no PDF existed at all; now that one
    # does, a card and a cover disagreeing about the edition is the first
    # thing a reader checks. The page count is NOT touched - the builder of
    # the PDF refuses to write anything other than 12 pages, so the card's
    # "12 pages" is enforced at the other end.
    # ---- what the pricing-guide card promises ----
    # The card claimed "60+ products" and per-market shipping estimates. The
    # site's own price list has 20 rows and there is no 60-product list
    # anywhere, so the guide could not have met that without inventing
    # prices. The copy is brought down to what tools/build-pricing-guide.py
    # actually produces instead. Each claim must be found exactly once:
    # a promise that silently fails to update is the whole problem here.
    for was, now in GUIDE_CARD_CLAIMS:
        if html.count(was) != 1:
            die('pricing-guide card: %r appears %d times (want 1)'
                % (was[:48], html.count(was)))
        html = html.replace(was, now, 1)
    notes.append('rewrote %d pricing-guide card claims to match the PDF'
                 % len(GUIDE_CARD_CLAIMS))

    # ---- the sticky bar's scarcity line ----
    # It read "Limited Q3 Slots" into December, having been wrong since
    # October. A hard-coded quarter rots and nobody is reminded, so it is
    # replaced with a line that cannot go out of date rather than bumped to
    # the next quarter, which would be wrong again in weeks.
    if 'Limited Q3 Slots' in html:
        html = html.replace('Limited Q3 Slots', 'Limited Production Slots')
        notes.append('replaced the stale quarter label on the sticky bar')

    # ---- two blog cards that pointed at posts which do not exist ----
    # Both were in the React capture and both 404 on the live homepage:
    # a dead link on the most-crawled page of the site, sending visitors
    # and Googlebot into the 404 page from the one page that matters most.
    # The card headlines match real posts almost word for word, so these
    # are corrections, not redirects to something else.
    for dead, real in HOMEPAGE_DEAD_LINKS:
        if html.count('"%s"' % dead) != 1:
            die('homepage blog card %s appears %d times (want 1)'
                % (dead, html.count('"%s"' % dead)))
        if not (DIST / real.strip('/') / 'index.html').exists():
            die('cannot repoint %s - %s does not exist either' % (dead, real))
        html = html.replace('"%s"' % dead, '"%s"' % real, 1)
        notes.append('repointed dead blog card %s -> %s' % (dead, real))

    stamp = 'PDF | 12 pages | Updated December 2026'
    for old_stamp in ('PDF | 12 pages | Updated July 2026',):
        if old_stamp in html:
            html = html.replace(old_stamp, stamp, 1)
            notes.append('restamped the pricing-guide card')
    if stamp not in html:
        die('the pricing-guide card no longer carries a date stamp this '
            'script recognises - check what the card says before shipping '
            'a guide it does not match')

    # ---- the two forms: which form_type the CRM files their leads under ----
    # This is not cosmetic. admin/leads.php groups by form_type, reports.php
    # charts it, and crm_lead_score() awards +10 for "Contact Form". Without
    # these attributes home-static.js falls back to its own 'contact', so
    # every homepage lead would arrive under a SIXTH name while the 79 real
    # ones sit under "Contact Form" - the series would split with nothing on
    # screen to say why.
    #
    # Both strings are the ones the BUNDLE sends, read out of it rather than
    # chosen here. Each form is identified by a field only IT has, and the
    # tagging refuses to run if that field is missing or if the other form's
    # field is present: a Tailwind class is a weak anchor, and a mislabelled
    # lead is silent damage.
    def hook_form(cls, form_type, mine, theirs):
        nonlocal html
        m = re.search(r'(<form) class="%s">' % re.escape(cls), html)
        if not m:
            die('the %s form (class %s) was not found in the capture'
                % (form_type, cls))
        end = html.find('</form>', m.end())
        if end == -1:
            die('the %s form is never closed' % form_type)
        body = html[m.end():end]
        if mine not in body:
            die('the form with class %s has no %s - it is not the %s form, '
                'and tagging it would mislabel every lead it takes'
                % (cls, mine, form_type))
        if theirs in body:
            die('the form with class %s contains %s, which belongs to the '
                'other form' % (cls, theirs))
        ins = m.end(1)
        html = html[:ins] + (' data-fab-form="%s"' % form_type) + html[ins:]
        notes.append('tagged the %s form' % form_type)

    hook_form('space-y-4', 'Free Pricing Guide Download',
              'placeholder="Business email"', 'name="product_type"')
    hook_form('space-y-6', 'Contact Form',
              'name="product_type"', 'placeholder="Business email"')

    # ---- calculator outputs ----
    # Each is matched on the class the bundle gave it AND on the shape of
    # the value it holds, so a span that merely shares a class cannot be
    # hooked by mistake. Every one is required: a calculator that updates
    # three of five figures is worse than one that updates none, because the
    # numbers would disagree with each other on screen.
    hook(r'(<span) class="text-white">\d[\d,]*</span>', 'data-fab-out="qty"',
         'calculator: quantity')
    hook(r'(<span) class="font-serif text-white">\$[\d.,]+</span>',
         'data-fab-out="unit"', 'calculator: unit price')
    hook(r'(<span) class="text-success-green text-sm">\d+% off</span>',
         'data-fab-out="disc"', 'calculator: discount')
    hook(r'(<span) class="font-serif text-fabrioza-green text-xl">\$[\d.,]+</span>',
         'data-fab-out="total"', 'calculator: total')
    hook(r'(<span) class="text-white text-sm">\d+ weeks</span>',
         'data-fab-out="weeks"', 'calculator: timeline')

    # ---- calculator default selections ----
    # React kept these in state, so the captured DOM marks nothing selected
    # and the browser silently picks each list's first option. Measured: the
    # rebuilt page opened on T-Shirt/Cotton/None at $8.00 where the live page
    # shows Hoodie/Cotton/Screen Print at $15.84.
    d = DEFAULTS or {}
    for key in ('product', 'fabric', 'method'):
        val = d.get(key)
        if not val:
            die('no default extracted for the %s select' % key)
        pat = '<option value="%s">' % val
        if html.count(pat) != 1:
            die('calculator: %r matches %d options (want 1)'
                % (pat, html.count(pat)))
        html = html.replace(pat, '<option value="%s" selected>' % val, 1)
        notes.append('calculator default: %s = %s' % (key, val))
    if d.get('qty'):
        pat = 'type="range" value="%s"' % d['qty']
        if pat not in html:
            notes.append('NOTE: range value is not %s - left as captured' % d['qty'])

    # ---- chat ----
    # The panel is SPLICED IN from a second capture rather than taken from
    # this one. React removes the toggle button while the panel is open, and
    # by the time a chat-open capture can be taken the welcome popup
    # (fab-popup.js, not React) has fired on its own timer - that capture has
    # 3 forms, a popup baked into the markup and no chat button. So the base
    # is the CLOSED page and only the panel is lifted across.
    hook(r'(<button)[^>]*aria-label="Open chat"', 'data-fab="chat-open"',
         'chat open button')

    if CHAT_PANEL:
        panel = CHAT_PANEL.read_text(encoding='utf-8')
        if 'Get My 10% Discount' in panel or '<form' in panel:
            die('the chat panel file carries the popup or a form')
        # hidden until JS shows it, so a visitor without JS is not met by a
        # dead chat window sitting over the page
        panel = panel.replace(
            '<div class="fixed bottom-24 right-6 z-50 w-80',
            '<div data-fab="chatpanel" hidden class="fixed bottom-24 right-6 z-50 w-80', 1)
        panel = panel.replace(
            '<button class="text-white/70 hover:text-white transition-colors p-1">',
            '<button data-fab="chat-close" aria-label="Close chat" '
            'class="text-white/70 hover:text-white transition-colors p-1">', 1)
        panel = panel.replace(
            '<div class="flex-1 overflow-y-auto p-4 space-y-4 bg-gray-50/50">',
            '<div data-fab="chat-log" class="flex-1 overflow-y-auto p-4 '
            'space-y-4 bg-gray-50/50">', 1)
        # The opening greeting, marked so home-static.js can seed the
        # transcript it later emails us with the line the visitor actually
        # saw. It is marked rather than found by shape: the first attempt
        # walked the log for leaf <div>s and picked up the timestamp, the
        # "Get a Human Quote" buttons and the quick-reply row as if the bot
        # had said them - five entries instead of one, which also tripped
        # the four-message counter a message early.
        greet = ('<div class="p-3 text-sm leading-relaxed rounded-2xl '
                 'bg-white border border-gray-200 text-gray-800 '
                 'rounded-bl-md shadow-sm">')
        if panel.count(greet) != 1:
            die('chat greeting bubble: %d matches (want 1)'
                % panel.count(greet))
        panel = panel.replace(
            greet, greet[:4] + ' data-fab="chat-greeting"' + greet[4:], 1)
        # the send button ships disabled (React enabled it once the input had
        # text); enable it and let the handler ignore an empty box
        panel = panel.replace('<button disabled="" class="w-10 h-10 bg-fabrioza-green',
                              '<button data-fab="chat-send" aria-label="Send message" '
                              'class="w-10 h-10 bg-fabrioza-green', 1)
        n_q = panel.count('<button class="text-xs px-3 py-2 bg-white border border-gray-200')
        panel = panel.replace('<button class="text-xs px-3 py-2 bg-white border border-gray-200',
                              '<button data-fab="chat-quick" class="text-xs px-3 py-2 '
                              'bg-white border border-gray-200')
        for need, label in (('data-fab="chatpanel"', 'panel wrapper'),
                            ('data-fab="chat-close"', 'close button'),
                            ('data-fab="chat-log"', 'message log'),
                            ('data-fab="chat-send"', 'send button')):
            if panel.count(need) != 1:
                die('chat panel: %s hooked %d times (want 1)'
                    % (label, panel.count(need)))
        if n_q < 3:
            die('chat panel: only %d quick-reply buttons hooked' % n_q)
        # place it next to the button that opens it
        m = re.search(r'<button[^>]*aria-label="Open chat"', html)
        if not m:
            die('chat button vanished before the panel could be placed')
        html = html[:m.start()] + panel + html[m.start():]
        notes.append('spliced the chat panel (%d chars, %d quick replies)'
                     % (len(panel), n_q))

    notes.append('%d -> %d chars' % (before, len(html)))
    return html, notes


# ------------------------------------------------------------- assemble
def main():
    if CAPTURE is None or not CAPTURE.exists():
        die('pass --capture <rendered-dom.html>')

    raw = SRC.read_bytes()
    crlf = raw.count(b'\r\n')
    src = raw.decode('utf-8')

    global DEFAULTS
    data = extract_from_bundle()
    DEFAULTS = data.get('defaults')

    cap = CAPTURE.read_text(encoding='utf-8')
    body, notes = clean_capture(cap)
    print('capture:')
    for n in notes:
        print('   -', n)
    print('\nextracted from the bundle (never retyped):')
    print('   base   ', data['base'][:70])
    print('   fabric ', data['fabric'][:70])
    print('   method ', data['method'][:70])
    print('   disc   ', data['disc'])
    print('   chat   %d replies + fallback' % data['chat'].count('":"'))

    # ---- head: drop the React bundle, add our css/js ----
    head_end = src.index('</head>')
    head = src[:head_end]
    n_pre = len(re.findall(r'<link rel="modulepreload"[^>]*index-[^>]*>', head))
    head = re.sub(r'<link rel="modulepreload"[^>]*index-[^>]*>', '', head)
    n_scr = len(re.findall(
        r'<script[^>]*src="/assets/index-[^"]*"[^>]*></script>', head))
    head = re.sub(r'<script[^>]*src="/assets/index-[^"]*"[^>]*></script>',
                  '', head)
    if n_scr == 0:
        die('the React bundle <script> was not found in <head> - nothing removed')
    print('\nhead: removed %d modulepreload + %d bundle script tag(s)'
          % (n_pre, n_scr))

    add = ('<link rel="stylesheet" href="/assets/site-nav.css?v=%s">'
           '<link rel="stylesheet" href="/assets/home-static.css?v=%s">'
           % (VER, VER))
    head = head + add

    # ---- body: root contents replaced, tail kept verbatim ----
    rm = re.search(r'(?s)<div id="root"[^>]*>.*?</div>\s*', src)
    # the root's own closing tag must be found by depth, not by the first </div>
    i = src.index('<div id="root"')
    d = 0
    for m in re.finditer(r'<div\b[^>]*>|</div>', src[i:]):
        d += 1 if m.group(0).startswith('<div') else -1
        if d == 0:
            root_end = i + m.end()
            break
    else:
        die('could not find the end of <div id="root">')

    tail = src[root_end:head_end if head_end > root_end else len(src)]
    tail = src[root_end:]

    new_root = '<div id="root">' + nav_header() + body + '</div>'

    out = (head + '</head>' + src[head_end + len('</head>'):i]
           + new_root + tail)

    # scripts: the bundle is gone, add ours before </body>
    js = ('<script src="/assets/home-static-data.js?v=%s" defer></script>'
          '<script src="/assets/home-static.js?v=%s" defer></script>' % (VER, VER))
    jsnav = '<script src="/assets/site-nav.js?v=%s" defer></script>' % VER
    k = out.rfind('</body>')
    if k < 0:
        die('no </body>')
    out = out[:k] + jsnav + js + out[k:]

    # ---------------------------------------------------- verification
    p = []
    if 'index-C6' in out or re.search(r'/assets/index-[A-Za-z0-9_-]+\.js', out):
        p.append('a reference to the React bundle survived')
    if out.count('<div id="root"') != 1:
        p.append('root div count is %d' % out.count('<div id="root"'))
    if out.count('<header class="fz-nav">') != 1:
        p.append('expected exactly one .fz-nav header')
    h1 = re.findall(r'(?s)<h1[^>]*>(.*?)</h1>', out)
    if len(h1) != 1:
        p.append('%d <h1> tags (want 1)' % len(h1))
    for dead, _ in HOMEPAGE_DEAD_LINKS:
        if dead in out:
            p.append('dead blog link %s is back on the homepage'
                     % dead)
    q = re.findall(r'Q[1-4]\s+[Ss]lots', out)
    if q:
        p.append('a dated quarter label is back on the page (%s) - it will '
                 'be wrong within weeks and nobody will notice' % ', '.join(q))
    if 'ld+json-disabled' in out:
        p.append('the disabled JSON-LD survived')
    if '555-0192' in out:
        p.append('the fictional 555 phone number survived')
    if out.count('fz-nav__droptog') != 5:
        p.append('expected 5 mega-menu triggers, found %d'
                 % out.count('fz-nav__droptog'))
    for need in ('id="calculator"', 'data-fab="calc"', 'data-fab="cookie"',
                 'data-fab="stickybar"', 'data-fab="progress"',
                 'data-fab-out="qty"', 'data-fab-out="unit"',
                 'data-fab-out="disc"', 'data-fab-out="total"',
                 'data-fab-out="weeks"',
                 'data-fab="chatpanel"', 'data-fab="chat-open"',
                 'data-fab="chat-greeting"',
                 'data-fab-form="Contact Form"',
                 'data-fab-form="Free Pricing Guide Download"',
                 'name="design"', 'name="message"'):
        if out.count(need) != 1:
            p.append('%s appears %d times (want 1)' % (need, out.count(need)))
    for key in ('product', 'fabric', 'method'):
        v = (DEFAULTS or {}).get(key)
        if v and ('<option value="%s" selected>' % v) not in out:
            p.append('calculator default %s=%s is not marked selected' % (key, v))
    if out.count('<form') != 2:
        p.append('expected 2 forms, found %d' % out.count('<form'))
    # every image referenced must exist
    for s in set(re.findall(r'<img[^>]+src="/([^"]+)"', out)):
        if not (DIST / s).exists():
            p.append('missing image /%s' % s)
    if out.encode('utf-8').count(b'\r\n') != crlf:
        p.append('line endings changed')

    if p:
        print('\nREFUSING TO WRITE - %d problem(s):' % len(p))
        for x in p:
            print('   *', x)
        sys.exit(1)

    words = len(re.sub(r'<[^>]+>', ' ',
                re.sub(r'(?s)<(script|style)\b.*?</\1>', ' ', out)).split())
    links = len(set(re.findall(r'href="(/[^"#?]*)"', out)))
    print('\nverification: clean')
    print('   %d bytes, ~%d words in the HTML, %d distinct internal links'
          % (len(out.encode('utf-8')), words, links))

    OUT.write_bytes(out.encode('utf-8'))
    print('\nWROTE %s' % OUT)
    if not APPLY:
        print('(preview only - dist/index.html is untouched)')

    # The prices and the canned replies are written out as JS, straight
    # from the bundle, so home-static.js never contains a retyped number
    # or a retyped customer-facing sentence.
    #
    # These are JS OBJECT LITERALS (unquoted keys, an arrow function),
    # NOT JSON - a .json file holding them would be unreadable by any
    # JSON parser, which is what the first version of this wrote.
    nl = chr(10)
    body_js = nl.join([
        '/* GENERATED by tools/build-static-homepage.py - do not edit.',
        '   Every value below is extracted from the React bundle',
        '   (' + BUNDLE.name + '), never retyped: these are prices and',
        '   customer-facing sentences, where a typo ships silently. */',
        'window.FAB_HOME = {',
        '  base: ' + data['base'] + ',',
        '  fabric: ' + data['fabric'] + ',',
        '  method: ' + data['method'] + ',',
        '  disc: ' + data['disc'] + ',',
        '  chat: ' + data['chat'] + ',',
        '  chatFallback: ' + js_string(data['chat_fallback']) + ',',
        '  chatEmailAsk: ' + js_string(data['chat_email_ask']) + ',',
        '  chatEmailThanks: ' + js_string(data['chat_email_thanks']),
        '};',
        '',
    ])
    dataf = DIST / 'assets' / 'home-static-data.js'
    dataf.write_text(body_js, encoding='utf-8', newline=nl)
    print('wrote %s (calculator + chat, extracted from %s)'
          % (dataf.relative_to(ROOT), BUNDLE.name))


main()
