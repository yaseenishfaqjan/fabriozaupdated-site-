# -*- coding: utf-8 -*-
"""One navigation, built from one source, applied to every static page.

    python -I tools/build-nav.py              # dry run, reports every page
    python -I tools/build-nav.py --apply

WHY THIS EXISTS, measured 10 Nov 2026 across 161 pages:

  * 101 pages had a WHITE top bar with grey links, 42 had a NEAR-BLACK one
    with white links, 3 had a dark gradient. Half the site looked like a
    different website from the other half.
  * 13 pages had a header with NO NAVIGATION AT ALL - just a logo and a
    tagline. Among them /moq-calculator, /streetwear-manufacturer,
    /private-label-clothing-manufacturer and /custom-hoodie-manufacturer:
    high-intent pages where a visitor had no route to pricing or the quote
    form. /blog had no header whatsoever.
  * 35 distinct link-sets. The customer's words were that each page shows
    "different new words, different new buttons".

The bar is DARK because the homepage's is: its nav renders white links over
a dark hero, so a white subpage bar is the jolt. Matching it is what makes a
subpage feel like the same site.

THREE THINGS THAT WOULD SILENTLY BREAK, all handled below:

1. The CTA is "/?from=<this page>#contact" - a PER-PAGE value that carries
   attribution into the homepage enquiry form. A constant CTA href would
   destroy that on 161 pages and nothing would error. It is rebuilt per page.
2. The six translated languages must NOT be overwritten with English. Their
   labels here were READ OFF their own landing pages, not translated by me.
   Spanish points at its own /precios-fabricacion-ropa; the others have no
   translated pricing page and point at /pricing, exactly as they already did.
3. Line endings are mixed per file in this repo and git converts nothing.
   The injected markup is therefore a SINGLE LINE containing no newline at
   all, so no file's endings can change and no diff can balloon.
"""
import io
import pathlib
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / 'dist'
APPLY = '--apply' in sys.argv
VER = '20261203'   # bump whenever site-nav/site-motion assets change:
                       # they are served immutable for a year under a fixed
                       # filename, so an unchanged ?v= reaches nobody who has
                       # visited before - the edge keeps answering HIT.

# ---------------------------------------------------------------- link sets
# English: 7 links + CTA. Every destination was checked to exist and to
# already hold strong inbound links. /brand-launch, /design and
# /print-on-demand-alternative are deliberately NOT here - they are funnel
# landing pages, and they keep 4, 6 and 3 body links respectively, so
# dropping them from the nav does not orphan any of them (checked).
EN = [
    ('Home', '/'),
    ('Collections', '/what-we-make'),
    # /design is the configurator: garment, fabric, GSM, 10 decoration
    # methods, colourway, placement, artwork upload and a live mockup. It
    # has produced 0 of 224 leads, and the reason is discoverability, not
    # the tool - measured 14 Nov 2026 it was linked from 0 navs, 0 footers
    # and 6 page bodies out of 161 pages. I REMOVED it from the nav on
    # 10 Nov (it was on 38 pages) because it still had body links; that was
    # the wrong call for the one page that turns a browser into a specified
    # enquiry.
    ('Design', '/design'),
    # /team-designer is the TEAM tool: jersey colours, club logo, and a squad
    # list that becomes a per-player print pack. Distinct from /design, which
    # configures one garment. Named "Kit Designer" rather than a second
    # "Designer" so the two are told apart at a glance in the bar.
    #
    # Added to the nav on arrival rather than later, because the comment above
    # is the record of what happens otherwise: the configurator sat at 0 of 224
    # leads while it was linked from 0 navs and 0 footers.
    ('Kit Designer', '/team-designer'),
    # The premium offer: fabric developed for one brand, 300+ pieces.
    # In the bar because it is the highest-value enquiry on the site and
    # an orphaned offer page converts nobody - see the note above.
    ('Custom Fabric', '/custom-fabric-development'),
    ('Sportswear', '/sportswear-catalog'),
    ('Pricing', '/pricing'),
    ('Samples', '/sample-order'),
    ('Blog', '/blog'),
    ('About', '/about'),
]
EN_CTA = 'Get a Quote'

# ------------------------------------------------------------- mega-menu
# Added Dec 2026. The flat EN bar above is KEPT, not deleted: it is still the
# shape used by the six translated pages, and it is the record of what the
# bar was. For English pages the five entries below replace most of it.
#
# WHY. Measured across the 155 pages before this change, counting how many
# pages link to each page:
#
#     /what-we-make                154   <- in the bar
#     /sportswear-catalog          129   <- in the bar
#     /custom-hoodie-manufacturer   15
#     /custom-t-shirts               7
#     /custom-tracksuits             6
#     /custom-jackets                6
#     /custom-joggers                6
#     /premium-tshirts               5
#
# Being in this bar is worth about 150 inbound links, and the two pages that
# had it were the two generic ones. Every page named below already existed
# and carries 777-1451 words; nothing here links to a stub.
#
# EVERY DESTINATION IS CHECKED TO EXIST before anything is written (see
# check_mega_targets). A menu pointing at a 404 is worse than no menu: it is
# shipped on 154 pages at once and it tells a crawler the site is broken.
#
# THE SAME GARMENT PAGE APPEARS UNDER MEN'S, WOMEN'S AND KIDS. That is
# intentional and was the owner's choice: /custom-hoodie-manufacturer is one
# page covering all three, not three pages. Duplicate links from one page are
# collapsed by search engines and cost nothing; what they buy is a visitor
# finding hoodies from whichever column they opened.
#
# THE SIX TRANSLATED PAGES DO NOT GET THIS MENU. Their labels in LANGS were
# read verbatim off their own landing pages and none of them is my
# translation. "Women's", "Tracksuits" and "Puff Print" in six languages
# would be, and a guessed category name on a commercial nav is worse than an
# English bar that is known to be correct. They keep the flat nav above.
#
# (label, section href, columns) - columns is None for a plain bar link.
# A column is (heading or None, [(label, href), ...]).
MEGA = [
    ("Men's", '/mens-collection', [
        (None, [
            ('T-Shirts', '/custom-t-shirts'),
            ('Hoodies', '/custom-hoodie-manufacturer'),
            ('Tracksuits', '/custom-tracksuits'),
            ('Joggers', '/custom-joggers'),
            ('Jackets', '/custom-jackets'),
            ('Fleece', '/custom-fleece'),
            ('Outerwear', '/custom-outerwear'),
            ('Polos', '/custom-golf-polos'),
        ]),
    ], ('All Menswear', '/mens-collection')),

    ("Women's", '/womens-collection', [
        (None, [
            ('T-Shirts', '/custom-t-shirts'),
            ('Hoodies', '/custom-hoodie-manufacturer'),
            ('Tracksuits', '/custom-tracksuits'),
            ('Joggers', '/custom-joggers'),
            ('Jackets', '/custom-jackets'),
            ('Activewear', '/activewear-manufacturer'),
            ('Plus Size', '/plus-size'),
            ('Intimate &amp; Lounge', '/intimate-apparel'),
        ]),
    ], ("All Womenswear", '/womens-collection')),

    ('Kids', '/kids-clothing', [
        (None, [
            ('T-Shirts', '/custom-t-shirts'),
            ('Hoodies', '/custom-hoodie-manufacturer'),
            ('Tracksuits', '/custom-tracksuits'),
            ('Jackets', '/custom-jackets'),
            ('Fleece', '/custom-fleece'),
            ('Teamwear', '/custom-teamwear'),
            ('School &amp; Club Kits', '/university-club-kits'),
        ]),
    ], ('All Kidswear', '/kids-clothing')),

    ('Sportswear', '/sportswear-catalog', [
        ('Team Sports', [
            ('Soccer', '/soccer-kits'),
            ('Football', '/football-kits'),
            ('Basketball', '/basketball-kits'),
            ('Baseball', '/baseball-kits'),
            ('Cricket', '/cricket-uniform-manufacturer'),
            ('Rugby', '/rugby-kit-manufacturer'),
            ('Volleyball', '/custom-volleyball-uniforms'),
        ]),
        ('More Sports', [
            ('Esports', '/custom-esports-jerseys'),
            ('Cheer', '/custom-cheer-uniforms'),
            ('Fightwear', '/fightwear-manufacturer'),
            ('Track', '/custom-track-uniforms'),
            ('Lacrosse', '/custom-lacrosse-uniforms'),
            ('Custom Jerseys', '/custom-jerseys'),
            ('Team Uniforms', '/team-uniform-manufacturer'),
        ]),
    ], ('Full Sportswear Catalogue', '/sportswear-catalog')),

    ('Services', '/what-we-make', [
        ('Manufacturing', [
            ('Private Label', '/private-label-clothing-manufacturer'),
            ('Cut &amp; Sew', '/cut-and-sew-manufacturer'),
            ('Sublimation', '/sublimation-printing'),
            ('Embroidery', '/embroidery-digitizing'),
            ('Puff Print', '/puff-print-streetwear'),
            ('Custom Patches', '/custom-patches'),
            ('Custom Fabric', '/custom-fabric-development'),
        ]),
        ('Uniforms &amp; Work', [
            ('Workwear', '/custom-workwear'),
            ('Medical Scrubs', '/medical-scrubs'),
            ('Streetwear', '/streetwear-manufacturer'),
            ('Premium Hoodies', '/premium-hoodies'),
            ('Premium T-Shirts', '/premium-tshirts'),
            ('Bulk &amp; Wholesale', '/bulk-clothing-manufacturer'),
        ]),
        ('Tools &amp; Company', [
            ('Kit Designer', '/team-designer'),
            ('Tech Pack Template', '/tech-pack-template'),
            ('MOQ Calculator', '/moq-calculator'),
            ('Order a Sample', '/sample-order'),
            ('Blog', '/blog'),
            ('About', '/about'),
        ]),
    ], ('All Collections', '/what-we-make')),
]

# Plain links that stay in the bar beside the five menus. /design is here
# and NOT buried in a panel for the reason recorded above: it produced 0 of
# 224 leads while it was linked from 0 navs, and that was a discoverability
# fault, not a tool fault.
EN_FLAT = [
    ('Design', '/design'),
    ('Pricing', '/pricing'),
]

CHEVRON = ('<svg viewBox="0 0 10 6" fill="none" aria-hidden="true">'
           '<path d="M1 1l4 4 4-4" stroke="currentColor" stroke-width="1.6"'
           ' stroke-linecap="round" stroke-linejoin="round"/></svg>')


def check_mega_targets():
    """Every menu destination must exist. Fatal, before anything is written."""
    bad = []
    for label, href, cols, allrow in MEGA:
        targets = [href, allrow[1]] + [h for _c, items in cols for _l, h in items]
        for t in targets:
            if not (DIST / t.strip('/') / 'index.html').exists():
                bad.append('%s -> %s' % (label, t))
    for _l, h in EN_FLAT:
        if not (DIST / h.strip('/') / 'index.html').exists():
            bad.append('bar -> %s' % h)
    if bad:
        sys.exit('FATAL: menu points at pages that do not exist:\n  '
                 + '\n  '.join(bad))
    n = sum(1 + 1 + sum(len(i) for _c, i in c) for _l, _h, c, _a in MEGA)
    print('mega-menu: %d destinations, all present' % (n + len(EN_FLAT)))


# Read verbatim off each language's own landing page on 10 Nov 2026.
# Nothing in this table is my translation.
LANGS = {
    'es': ([('Inicio', '/'), ('Colecciones', '/what-we-make'), ('Blog', '/blog'),
            ('Precios', '/precios-fabricacion-ropa')], 'Pedir presupuesto'),
    'de': ([('Startseite', '/'), ('Kollektionen', '/what-we-make'), ('Blog', '/blog'),
            ('Preise', '/pricing')], 'Angebot anfordern'),
    'fr': ([('Accueil', '/'), ('Collections', '/what-we-make'), ('Blog', '/blog'),
            ('Tarifs', '/pricing')], 'Demander un devis'),
    'it': ([('Home', '/'), ('Collezioni', '/what-we-make'), ('Blog', '/blog'),
            ('Prezzi', '/pricing')], 'Richiedi un preventivo'),
    'nl': ([('Home', '/'), ('Collecties', '/what-we-make'), ('Blog', '/blog'),
            ('Prijzen', '/pricing')], 'Offerte aanvragen'),
    # "Início" - the accent is on the SECOND i. Written as "Ínicio"
    # it is a misspelling, which is what this file shipped on the first run.
    'pt': ([('Início', '/'), ('Coleções', '/what-we-make'), ('Blog', '/blog'),
            ('Preços', '/pricing')], 'Pedir orçamento'),
}
CONTACT = {'es': 'Contacto', 'de': 'Kontakt', 'fr': 'Contact',
           'it': 'Contatti', 'nl': 'Contact', 'pt': 'Contacto'}


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('"', '&quot;')


def nav_html(page_path, lang):
    """The whole top bar for one page, as a single line (see docstring)."""
    quote = '/?from=%s#contact' % page_path
    if lang in LANGS:
        links, cta = LANGS[lang]
        links = list(links) + [(CONTACT[lang], quote)]
    else:
        links, cta = list(EN), EN_CTA

    # Links carrying ?from= are the homepage with an attribution parameter.
    # They declare a canonical to "/" and are correct, but Search Console
    # showed Google crawling 160 of them (10 Nov 2026) - on a site with 161
    # real pages, half the crawl budget spent re-reading the homepage.
    # rel="nofollow" stops them being followed; robots.txt stops them being
    # crawled at all, including the ~85 more that live in page bodies and
    # that this generator does not control. Humans and the attribution
    # itself are unaffected.
    def anchor(label, href, extra=''):
        rel = ' rel="nofollow"' if href.startswith('/?from=') else ''
        return '<a href="%s"%s%s>%s</a>' % (esc(href), rel, extra, esc(label))

    def here(href):
        return href != '/' and href.rstrip('/') == page_path.rstrip('/')

    out = []
    if lang in LANGS:
        for label, href in links:
            out.append(anchor(label, href, ' aria-current="page"' if here(href) else ''))
    else:
        # Labels in MEGA/EN_FLAT are author-written constants and already
        # carry their own entities (Cut &amp; Sew). They are emitted
        # VERBATIM - running esc() over them would ship "&amp;amp;".
        # Hrefs still go through esc().
        for i, (label, sec_href, cols, allrow) in enumerate(MEGA):
            pid = 'fz-panel-%d' % i
            inner = []
            for heading, items in cols:
                col = ['<div class="fz-nav__col">']
                if heading:
                    col.append('<span class="fz-nav__colh">%s</span>' % heading)
                for l, h in items:
                    cur = ' aria-current="page"' if here(h) else ''
                    col.append('<a href="%s"%s>%s</a>' % (esc(h), cur, l))
                col.append('</div>')
                inner.append(''.join(col))
            al, ah = allrow
            inner.append('<div class="fz-nav__col">'
                         '<a class="fz-nav__all" href="%s"%s>%s &rarr;</a>'
                         '</div>'
                         % (esc(ah), ' aria-current="page"' if here(ah) else '', al))

            # Mark the section the visitor is inside. Checked against every
            # destination in the panel, not just the section href, so a
            # visitor on /custom-joggers sees Men's and Women's marked.
            in_section = here(sec_href) or here(ah) or any(
                here(h) for _c, items in cols for _l, h in items)
            mark = ' data-section="current"' if in_section else ''

            out.append(
                '<div class="fz-nav__drop">'
                '<button class="fz-nav__droptog" type="button"'
                ' aria-expanded="false" aria-controls="%s"%s>%s%s</button>'
                '<div class="fz-nav__panel" id="%s">'
                '<div class="fz-nav__panelin">%s</div></div></div>'
                % (pid, mark, label, CHEVRON, pid, ''.join(inner)))

        for label, href in EN_FLAT:
            out.append(anchor(label, href, ' aria-current="page"' if here(href) else ''))

    out.append('<a class="fz-nav__cta" href="%s" rel="nofollow">%s</a>'
               % (esc(quote), esc(cta)))

    return (
        '<header class="fz-nav"><div class="fz-nav__bar">'
        '<a class="fz-nav__brand" href="/">'
        '<img src="/images/fabrioza-logo-sm.jpg" alt="FABRIOZA" width="34" height="34">'
        '<span>FABRIOZA</span></a>'
        '<button class="fz-nav__toggle" type="button" aria-expanded="false"'
        ' aria-controls="fz-nav-menu" aria-label="Menu">'
        '<span></span><span></span><span></span></button>'
        '<nav class="fz-nav__menu" id="fz-nav-menu" aria-label="Main">'
        + ''.join(out) +
        '</nav></div></header>'
    )


# Two stylesheets and two scripts, all shared, all cached for a year.
# site-motion.* is the scroll/hover motion. It is separate from the nav on
# purpose: the nav must work even if motion is ever pulled, and motion is the
# piece most likely to be reverted on taste.
ASSETS = [
    ('css', 'site-nav.css'),
    ('css', 'site-motion.css'),
    # First of the scripts deliberately: it drains the queue the head
    # snippet filled, so faults are reported before the other two have had
    # a chance to add their own.
    ('js', 'error-tracker.js'),
    ('js', 'site-nav.js'),
    ('js', 'site-motion.js'),
    ('js', 'quote-drawer.js'),
]

# The error QUEUE, injected into <head> so it is listening before any other
# script on the page - including the inline ones, which run during parsing
# and therefore before every deferred file. It does the minimum: catch, and
# hand over to error-tracker.js once that has loaded. All the real logic
# (filtering, dedupe, sending) is in the cached file, not repeated into 156
# pages.
#
# A single line with no newline, like everything else this script injects,
# because line endings are mixed per file here and git converts nothing.
ERR_SNIPPET = (
    '<script>window.__fabErrQ=[];(function(){function q(t,e){try{'
    'if(window.__fabErrDrain){window.__fabErrDrain(t,e);return}'
    'if(window.__fabErrQ.length<20){window.__fabErrQ.push({type:t,e:e})}'
    '}catch(x){}}'
    "addEventListener('error',function(e){q('error',e)},true);"
    "addEventListener('unhandledrejection',function(e){q('unhandledrejection',e)})"
    '})();</script>'
)
CSS_LINK = ''.join('<link rel="stylesheet" href="/assets/%s?v=%s">' % (n, VER)
                   for k, n in ASSETS if k == 'css')
JS_TAG = ''.join('<script src="/assets/%s?v=%s" defer></script>' % (n, VER)
                 for k, n in ASSETS if k == 'js')

HEADER_RE = re.compile(r'<header[\s>].*?</header>', re.S)

check_mega_targets()

stats = {'replaced': 0, 'inserted': 0, 'skipped': 0, 'already': 0}
problems = []

pages = sorted(DIST.glob('**/index.html'))
for p in pages:
    rel = p.relative_to(DIST).parent
    # The homepage is in, since 2 Dec 2026. It used to be skipped because it
    # rendered its own nav out of the React bundle; it is static now and
    # carries the same .fz-nav bar, so excluding it meant the page most
    # likely to need a menu change was the only one this generator could not
    # reach.
    #
    # page_path is special-cased deliberately: rel is '.' here, so
    # '/' + rel.as_posix() gives '/.', and the CTA would read
    # "/?from=/.#contact" on this page and nowhere else. Nothing errors.
    page_path = '/' if str(rel) == '.' else '/' + rel.as_posix()
    # newline='' so Python performs no line-ending translation on read or
    # write; this repo has mixed CRLF/LF per file and git converts nothing.
    with open(p, 'r', encoding='utf-8', newline='') as fh:
        s = fh.read()

    lm = re.search(r'<html[^>]*\blang="([^"]+)"', s)
    lang = (lm.group(1) if lm else 'en').split('-')[0]
    if lang not in LANGS:
        lang = 'en'

    new_header = nav_html(page_path, lang)

    m = HEADER_RE.search(s)
    if m:
        old = m.group(0)
        # Guard: only replace a SITE header. If the first <header> on a page
        # were an article or section header, replacing it would delete real
        # content. Every site header here carries the logo or a link to "/".
        if 'fz-nav' in old:
            s2 = s[:m.start()] + new_header + s[m.end():]
            stats['already'] += 1
        elif ('fabrioza-logo' in old) or ('href="/"' in old):
            s2 = s[:m.start()] + new_header + s[m.end():]
            stats['replaced'] += 1
        else:
            problems.append('%s: first <header> is not the site header - SKIPPED' % page_path)
            stats['skipped'] += 1
            continue
    else:
        bm = re.search(r'<body[^>]*>', s)
        if not bm:
            problems.append('%s: no <header> and no <body> - SKIPPED' % page_path)
            stats['skipped'] += 1
            continue
        s2 = s[:bm.end()] + new_header + s[bm.end():]
        stats['inserted'] += 1

    # Stylesheets in the head, scripts deferred at the end.
    #
    # Previously injected tags are STRIPPED first and all of them re-added,
    # rather than each being added only when absent. An "insert if missing"
    # guard converges on whatever the file happened to gain first: when
    # site-motion was added later, every page already carrying site-nav.css
    # would have been skipped and never received it. Strip-and-rewrite means
    # a re-run always produces the current set, whatever a page has now.
    s2 = re.sub(r'<link rel="stylesheet" href="/assets/site-(?:nav|motion)\.css\?v=[^"]*">', '', s2)
    s2 = re.sub(r'<script src="/assets/(?:error-tracker|site-nav|site-motion|quote-drawer)\.js\?v=[^"]*" defer></script>', '', s2)
    # the head snippet too, matched on its own marker
    s2 = re.sub(r'<script>window\.__fabErrQ=\[\];.*?</script>', '', s2, flags=re.S)

    hm = re.search(r'</head>', s2, re.I)
    if not hm:
        problems.append('%s: no </head> - SKIPPED' % page_path)
        stats['skipped'] += 1
        continue
    s2 = s2[:hm.start()] + ERR_SNIPPET + CSS_LINK + s2[hm.start():]

    bm = re.search(r'</body>', s2, re.I)
    if bm:
        s2 = s2[:bm.start()] + JS_TAG + s2[bm.start():]
    else:
        s2 = s2 + JS_TAG

    if APPLY and s2 != s:
        with open(p, 'w', encoding='utf-8', newline='') as fh:
            fh.write(s2)

print('pages considered : %d (the homepage included)' % len(pages))
print('header replaced  : %d' % stats['replaced'])
print('header inserted  : %d  (pages that had none)' % stats['inserted'])
print('already fz-nav   : %d  (re-run, refreshed)' % stats['already'])
print('skipped          : %d' % stats['skipped'])
for x in problems:
    print('   !! ' + x)
print()
print('APPLIED' if APPLY else 'DRY RUN - nothing written. Pass --apply.')
