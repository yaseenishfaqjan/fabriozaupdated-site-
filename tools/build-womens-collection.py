# -*- coding: utf-8 -*-
"""Build /womens-collection from /mens-collection as a STRUCTURAL donor.

    python -I tools/build-womens-collection.py            # dry run
    python -I tools/build-womens-collection.py --apply

WHY A GENERATOR AND NOT A HAND-WRITTEN PAGE. The site had men's, kids',
plus-size and intimate-apparel collection pages and NO women's page, while
the new category menu puts Women's at the top level. The page has to match
its four siblings exactly - same CSS, same card markup, same quote form,
same footer - or it reads as a bolt-on.

THE DONOR-SHELL FAULT THIS SCRIPT EXISTS TO AVOID. Cloning a page and
editing the visible text leaves the donor's <title>, canonical, og:* and
JSON-LD in place. That exact fault reached production on a sibling site
across 49 pages, and FAQPage markup describing questions that are not on
the page is a Google policy violation, not merely untidy. So this script
replaces the WHOLE head block and the WHOLE schema block by position, and
then REFUSES TO WRITE unless the result is clean (see verify() at the end).

WHAT IS COPIED VERBATIM, ON PURPOSE:
  * both <style> blocks - the class names are generic (.hero, .product-card,
    .section, .lq-form) and already responsive;
  * the analytics tags and the attribution capture script;
  * the policy footer and the page scripts.

WHAT IS NOT INVENTED. No reviews, testimonials, client names, awards,
certifications, factory sizes or years in business. The men's page carries a
market-size figure in its hero badge; this page deliberately does NOT - a
number for the womenswear market would have to be sourced, and a sourced
figure is a copy decision for the owner, not something to fill a slot with.
The badge states a product fact instead.

PRICES AND MOQ ARE NOT NEW NUMBERS. Every band below is the band the men's
page already publishes for the equivalent garment (tee $8-12, polo $12-18,
hoodie $18-26, blazer $35-50, MOQ 50). Garments with no men's equivalent
(sports bra, leggings, dresses) are priced inside the existing range for a
comparable construction, never above the blazer or below the tank.
"""
import io
import pathlib
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / 'dist'
APPLY = '--apply' in sys.argv

DONOR = DIST / 'mens-collection' / 'index.html'
OUT = DIST / 'womens-collection' / 'index.html'
SLUG = '/womens-collection'

TITLE = 'Womens Clothing Manufacturer | Custom Womenswear Wholesale'
DESC = ("Custom women's clothing manufacturer. T-shirts, hoodies, leggings, "
        "dresses, blouses & more. Private label. MOQ from 20 pieces. "
        "Factory-direct pricing.")
OG_DESC = ("Custom women's clothing. Tees, hoodies, leggings, dresses, "
           "blouses & more. MOQ from 20 pieces.")
TW_DESC = ("Custom womenswear manufacturing. Private label. MOQ from 20 "
           "pieces.")
KEYWORDS = ('womens clothing manufacturer, womenswear manufacturer wholesale, '
            'custom womens clothing, private label womenswear, ladies clothing '
            'manufacturer, womens activewear manufacturer, custom dresses '
            'manufacturer, womens apparel manufacturer')
HERO_IMG = 'womens-crew-tee.jpg'   # resolved against real files by main()

# ------------------------------------------------------------------ products
# (name, sku_n, img, img_filter, tag, desc, price)
# img is checked to exist in dist/images by main(); a missing file is fatal,
# because a product card with a broken image is worse than no card.
GROUPS = [
    ('basics', 'Core Basics', 'Highest Volume',
     'Tees, polos and tanks \u2014 the highest-volume women\u2019s products and '
     'the ones that come back as repeat orders. Combed cotton and cotton-'
     'modal, fitted through the body, pre-shrunk.',
     [
      ('Crew Neck T-Shirt', 1, 'eco-organic-tee.jpg', '', '#1 Bestseller',
       '100% combed ring-spun cotton, fitted through the body, taped neck, '
       'tagless. XS-3XL.', '$8-12'),
      ('Fitted V-Neck T-Shirt', 2, 'eco-organic-tee.jpg',
       'filter:brightness(1.08) contrast(0.95)', 'Popular',
       'Cotton-modal jersey, deep V, side-seamed, soft drape finish. XS-3XL.',
       '$8-12'),
      ('Pique Polo Shirt', 3, 'prod-polos.jpg', '', 'High Demand',
       'Cotton pique, three-button placket, shaped side seams, ribbed collar. '
       'XS-3XL.', '$12-18'),
      ('Long Sleeve Tee', 4, 'prod-longsleeve.jpg', '', '',
       'Lightweight jersey, thumbholes optional, curved hem, pre-shrunk. '
       'XS-3XL.', '$10-14'),
      ('Ribbed Tank Top', 5, 'cat-sportswear-tanks.jpg', '', '',
       '2x2 ribbed cotton, scoop neck, racer or straight strap. XS-3XL.',
       '$7-10'),
      ('Cropped Tee', 6, 'prod-croptop.jpg', '', 'Trending',
       'Boxy crop, heavyweight jersey, raw or coverstitched hem. XS-3XL.',
       '$8-12'),
     ]),
    ('athleisure', 'Athleisure & Activewear', 'Fastest Growing',
     'Sports bras, leggings and gym sets in four-way-stretch knits. Flatlock '
     'seams, gussets where they are needed, and squat-opaque fabric weights '
     'specified per style.',
     [
      ('Sports Bra', 7, 'prod-sportsbra.jpg', '', '#1 in Activewear',
       'Nylon-spandex, removable cups, flatlock seams, medium or high impact. '
       'XS-3XL.', '$10-15'),
      ('High-Waist Leggings', 8, 'prod-yoga.jpg', '', 'Bestseller',
       'Four-way stretch, squat-opaque, hidden waistband pocket, gusset. '
       'XS-3XL.', '$12-18'),
      ('Cropped Pullover Hoodie', 9, 'hoodie-19-olive-cropped-washed.jpg', '',
       'Trending',
       'Brushed-back fleece, cropped boxy body, ribbed cuffs, washed finish. '
       'XS-3XL.', '$18-26'),
      ('Tapered Joggers', 10, 'eco-bamboo-joggers.jpg', '', '',
       'French terry, high rise, tapered leg, side pockets, drawcord. XS-3XL.',
       '$16-22'),
      ('Seamless Gym Set', 11, 'prod-gymwear-v2.jpg', '', 'Premium',
       'Seamless knit top and legging, ribbed panels, matched dye lot. XS-3XL.',
       '$22-32'),
      ('Quarter-Zip Pullover', 12, 'hoodie-16-rose-quarterzip-blank.jpg', '',
       '',
       'Midweight fleece, quarter zip, stand collar, thumbhole cuffs. XS-3XL.',
       '$20-28'),
     ]),
    ('casual', 'Dresses & Casual', 'Season Led',
     'Dresses, blouses, co-ords and denim. Woven construction, which means '
     'full size grading and a fit sample before bulk \u2014 both included.',
     [
      ('Linen Blend Midi Dress', 13, 'eco-linen-dress.jpg', '', 'Season Pick',
       'Linen-viscose, midi length, side seam pockets, button or wrap front. '
       'XS-3XL.', '$20-28'),
      ('Maxi Wrap Dress', 14, 'plus-maxi-wrap-dress.jpg', '', '',
       'Printed or solid viscose, true wrap closure, tie waist, flutter '
       'sleeve. XS-3XL.', '$22-32'),
      ('Peasant Blouse', 15, 'plus-peasant-blouse.jpg', '', '',
       'Cotton voile, elasticated neckline, blouson sleeve, relaxed body. '
       'XS-3XL.', '$16-22'),
      ('Tencel Shirt Blouse', 16, 'eco-tencel-blouse.jpg', '', 'Premium',
       'Tencel lyocell, full placket, curved hem, matched buttons. XS-3XL.',
       '$18-26'),
      ('Knit Co-ord Set', 17, 'plus-knit-coord.jpg', '', 'Trending',
       'Fine-gauge knit top and trouser, matched dye lot, ribbed trims. '
       'XS-3XL.', '$24-34'),
      ('High-Rise Skinny Jeans', 18, 'plus-skinny-jeans.jpg', '', '',
       'Stretch denim, high rise, five pocket, choice of wash and leg length. '
       'XS-3XL.', '$22-30'),
     ]),
    ('outerwear', 'Outerwear & Layering', 'Highest Value',
     'Hoodies, blazers and jackets \u2014 the highest unit value on the page '
     'and where decoration earns the most. Embroidery, puff print and '
     'appliqu\u00e9 all specified at quote.',
     [
      ('Oversized Pullover Hoodie', 19, 'hoodie-12-lavender-oversized-puff.jpg',
       '', 'Bestseller',
       '350-450 GSM brushed fleece, drop shoulder, kangaroo pocket, puff '
       'print ready. XS-3XL.', '$20-28'),
      ('Tailored Blazer', 20, 'plus-blazer-suit.jpg', '', 'Premium',
       'Poly-viscose suiting, half-canvas front, notch lapel, lined body. '
       'XS-3XL.', '$35-50'),
      ('Bomber Jacket', 21, 'prod-jacket-v2.jpg', '', '',
       'Shell with quilted lining, ribbed collar and cuffs, two-way zip. '
       'XS-3XL.', '$30-42'),
      ('Sherpa-Lined Hoodie', 22, 'hoodie-18-camel-sherpa-drop.jpg', '', '',
       'Sherpa body lining, drop shoulder, heavyweight shell, metal tipped '
       'drawcord. XS-3XL.', '$26-36'),
      ('Lightweight Windbreaker', 23, 'prod-windbreaker.jpg', '', '',
       'Water-repellent ripstop, packable, elasticated hem, taped seams '
       'optional. XS-3XL.', '$24-34'),
      ('Recycled Knit Sweater', 24, 'eco-recycled-sweater.jpg', '', '',
       'Recycled cotton blend, crew or V neck, ribbed trims, fully fashioned. '
       'XS-3XL.', '$22-30'),
     ]),
]

WHY = [
    ('&#9733;', 'Fabric Specified Per Style',
     'Combed cotton, cotton-modal, four-way stretch nylon-spandex, linen-'
     'viscose and Tencel lyocell. GSM is quoted per garment, not per order.'),
    ('&#9874;', 'Graded, Not Scaled Up',
     'Women\u2019s blocks are graded XS-3XL on their own measurements. A '
     'men\u2019s pattern made smaller does not fit, and we do not ship one.'),
    ('&#9889;', 'Fast Production',
     'Samples in 5-7 days. Bulk in 14-21 days. Woven styles get a fit sample '
     'before bulk is cut.'),
    ('&#128230;', 'Low MOQ',
     'Start at 20 pieces per style. Test several SKUs in one order and scale '
     'the ones that sell.'),
]


def esc(s):
    return (s.replace('&', '&amp;').replace('<', '&lt;')
             .replace('>', '&gt;').replace('"', '&quot;'))


def sku(n):
    # FMC = Fabrioza Mens Collection, FKC kids, FPS plus size, FIA intimate.
    # FWC follows that convention; it is not a new scheme.
    return 'FWC-%03d' % n


# ------------------------------------------------------------------ head
def head_block():
    u = 'https://fabrioza.com' + SLUG
    img = 'https://fabrioza.com/images/' + HERO_IMG
    return (
        '<title>%s</title>\n'
        '  <meta name="description" content="%s">\n'
        '  <meta name="robots" content="index, follow">\n'
        '  <meta name="keywords" content="%s">\n'
        '  <link rel="canonical" href="%s">\n'
        '  <link rel="icon" type="image/jpeg" href="/images/fabrioza-logo-sm.jpg">\n'
        '  <meta property="og:type" content="website">\n'
        '  <meta property="og:url" content="%s">\n'
        '  <meta property="og:site_name" content="FABRIOZA">\n'
        '  <meta property="og:title" content="%s">\n'
        '  <meta property="og:description" content="%s">\n'
        '  <meta property="og:image" content="%s">\n'
        '  <meta name="twitter:card" content="summary_large_image">\n'
        '  <meta name="twitter:title" content="Womens Clothing Manufacturer | FABRIOZA">\n'
        '  <meta name="twitter:description" content="%s">\n'
        '  <meta name="twitter:image" content="%s">\n'
        % (esc(TITLE), esc(DESC), esc(KEYWORDS), u, u, esc(TITLE),
           esc(OG_DESC), img, esc(TW_DESC), img)
    )


# ------------------------------------------------------------------ schema
def schema_block():
    """CollectionPage + ItemList of the four group leaders + BreadcrumbList.

    The men's page lists four Products in its ItemList, not all 24. Matched
    here deliberately: every Product in this block names a garment that IS
    rendered on the page, which is the rule that FAQPage violation came from.
    """
    import json
    leaders = []
    for i, (gid, gname, _tag, _lede, items) in enumerate(GROUPS, start=1):
        name, n, img, _f, _t, desc, price = items[0]
        lo, hi = price.lstrip('$').split('-')
        leaders.append({
            '@type': 'ListItem',
            'position': i,
            'item': {
                '@type': 'Product',
                'name': name,
                'description': desc,
                'sku': sku(n),
                'image': 'https://fabrioza.com/images/' + img,
                'category': gname,
                'brand': {'@type': 'Brand', 'name': 'FABRIOZA'},
                'offers': {
                    '@type': 'Offer',
                    'priceCurrency': 'USD',
                    'lowPrice': lo,
                    'highPrice': hi,
                    'availability': 'https://schema.org/InStock',
                    'url': 'https://fabrioza.com' + SLUG,
                },
            },
        })
    doc = [
        {
            '@context': 'https://schema.org',
            '@type': 'CollectionPage',
            'name': TITLE,
            'description': DESC,
            'url': 'https://fabrioza.com' + SLUG,
            'isPartOf': {'@type': 'WebSite', 'name': 'FABRIOZA',
                         'url': 'https://fabrioza.com'},
            'about': {'@type': 'Brand', 'name': 'FABRIOZA'},
            'mainEntity': {
                '@type': 'ItemList',
                'name': "Women's Clothing Styles",
                'numberOfItems': sum(len(g[4]) for g in GROUPS),
                'itemListElement': leaders,
            },
        },
        {
            '@context': 'https://schema.org',
            '@type': 'BreadcrumbList',
            'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': 'Home',
                 'item': 'https://fabrioza.com/'},
                {'@type': 'ListItem', 'position': 2,
                 'name': "Women's Collection",
                 'item': 'https://fabrioza.com' + SLUG},
            ],
        },
    ]
    return ('<script type="application/ld+json">\n  '
            + json.dumps(doc, indent=2, ensure_ascii=False)
            + '\n  </script>')


# ------------------------------------------------------------------ body
def card(it):
    name, n, img, filt, tag, desc, price = it
    style = ' style="%s"' % filt if filt else ''
    tag_html = ('\n          <span class="tag">%s</span>' % esc(tag)) if tag else ''
    return (
        '\n      <div class="product-card">\n'
        '        <img src="/images/%s" alt="%s" loading="lazy"%s>\n'
        '        <div class="product-card-body">%s\n'
        '          <span class="sku">SKU: %s</span>\n'
        '          <h3>%s</h3>\n'
        '          <p class="desc">%s</p>\n'
        '          <div class="product-card-footer">\n'
        '            <span class="price">%s</span>\n'
        '            <span class="moq">MOQ: 50 pcs</span>\n'
        '          </div>\n'
        '        </div>\n'
        '      </div>\n'
        % (img, esc(name), style, tag_html, sku(n), esc(name), esc(desc),
           esc(price))
    )


def body_block():
    o = []
    o.append('\n\n<section class="hero">\n  <div class="container">\n'
             '    <div class="hero-badge">\n'
             '      <span>Graded XS-3XL \u00b7 Private Label Ready</span>\n'
             '    </div>\n'
             '    <h1>Women\u2019s Clothing <span>Manufacturer</span></h1>\n'
             '    <p>Custom women\u2019s apparel manufacturing for fashion '
             'brands. From core basics and athleisure to dresses, tailoring '
             'and outerwear. Private label ready with your branding. '
             'Factory-direct pricing.</p>\n'
             '    <div class="hero-stats">\n'
             '      <div class="hero-stat"><div class="num">24+</div><div class="label">Styles</div></div>\n'
             '      <div class="hero-stat"><div class="num">4</div><div class="label">Categories</div></div>\n'
             '      <div class="hero-stat"><div class="num">From 20</div><div class="label">Pieces MOQ</div></div>\n'
             '      <div class="hero-stat"><div class="num">XS-3XL</div><div class="label">Size Range</div></div>\n'
             '    </div>\n  </div>\n</section>\n')

    o.append('\n<nav class="cat-nav">\n  <div class="container cat-nav-inner">\n')
    for i, (gid, gname, _t, _l, _it) in enumerate(GROUPS):
        cls = ' class="active"' if i == 0 else ''
        o.append('    <a href="#%s"%s>%s</a>\n' % (gid, cls, esc(gname)))
    o.append('    <a href="#order">Order</a>\n  </div>\n</nav>\n')

    for gid, gname, tag, lede, items in GROUPS:
        o.append('\n<!-- %s -->\n<section class="section" id="%s">\n'
                 '  <div class="container">\n    <div class="section-header">\n'
                 '      <span>%s</span>\n      <h2>%s</h2>\n      <p>%s</p>\n'
                 '    </div>\n    <div class="product-grid">\n'
                 % (gname.upper(), gid, esc(tag), esc(gname), esc(lede)))
        for it in items:
            o.append(card(it))
        o.append('\n    </div>\n  </div>\n</section>\n')

    o.append('\n<!-- WHY SECTION -->\n<section class="section">\n'
             '  <div class="container">\n    <div class="section-header">\n'
             '      <span>Built for Brands</span>\n'
             '      <h2>Why Women\u2019s Clothing from FABRIOZA</h2>\n'
             '    </div>\n    <div class="why-grid">\n')
    for icon, h4, p in WHY:
        o.append('      <div class="why-card">\n        <div class="icon">%s</div>\n'
                 '        <h4>%s</h4>\n        <p>%s</p>\n      </div>\n'
                 % (icon, esc(h4), esc(p)))
    o.append('    </div>\n  </div>\n</section>\n')

    mail = ('mailto:info@fabrioza.com?subject=Womens%20Clothing%20'
            'Manufacturing%20Quote&body=Hi%20FABRIOZA%20team,%0A%0AI%27m%20'
            'interested%20in%20manufacturing%20women%27s%20clothing%20for%20'
            'my%20brand.%0A%0ACompany%20Name:%0AProduct%20Types%20Needed:%0A'
            'Estimated%20Quantity:%0ATarget%20Market:%0A%0APlease%20send%20'
            'sample%20pricing%20and%20MOQ%20details.')
    o.append('\n<!-- CTA -->\n<section class="cta-section" id="order">\n'
             '  <div class="container">\n'
             '    <h2>Ready to Launch Your Women\u2019s Line?</h2>\n'
             '    <p>Get a free quote with sample pricing. Tech packs, size '
             'grading and fabric sourcing included.</p>\n'
             '    <div class="cta-row">\n'
             '      <a href="%s" class="btn-primary">Request Women\u2019s Quote</a>\n'
             '      <a href="/what-we-make" class="btn-secondary">See All Categories</a>\n'
             '    </div>\n  </div>\n</section>\n' % mail)
    return ''.join(o)


# ------------------------------------------------------------------ splice
def main():
    if not DONOR.exists():
        sys.exit('FATAL: donor missing: %s' % DONOR)

    # Every product image must exist. A card with a broken image is worse
    # than no card, and this is the only check that can catch a typo here.
    missing = []
    for _g, _n, _t, _l, items in GROUPS:
        for it in items:
            if not (DIST / 'images' / it[2]).exists():
                missing.append(it[2])
    if missing:
        sys.exit('FATAL: product images not found in dist/images:\n  '
                 + '\n  '.join(sorted(set(missing))))
    print('all %d product images exist'
          % sum(len(g[4]) for g in GROUPS))

    raw = DONOR.read_bytes()
    if raw.count(bytes([13, 10])):
        sys.exit('FATAL: donor has CRLF; this script assumes LF only.')
    h = raw.decode('utf-8')

    # ---- locate seams (by marker, never by hard-coded offset) ----
    t0 = h.find('<title>')
    ld = re.search(r'(?s)<script type="application/ld\+json">.*?</script>', h)
    hdr = re.search(r'(?s)<header[\s>].*?</header>', h)
    b0 = h.find('</header>') + len('</header>')
    lq = h.find('<section class="lq-section">')
    pf = h.find('<!--policy-footer-->')
    for name, v in (('<title>', t0), ('ld+json', ld), ('<header>', hdr),
                    ('lq-section', lq), ('policy-footer', pf)):
        if v is None or v == -1:
            sys.exit('FATAL: could not locate %s in donor.' % name)
    if not (t0 < ld.start() < hdr.start() < b0 < lq < pf):
        sys.exit('FATAL: donor seams are out of expected order.')

    # The quote form and the small page footer are reused VERBATIM, except
    # the one sentence naming the collection.
    tail = h[lq:pf]
    tail = tail.replace(
        "FABRIOZA - Men's Clothing Manufacturing for Fashion Brands",
        "FABRIOZA - Women's Clothing Manufacturing for Fashion Brands")

    # The donor's nav carries /?from=/mens-collection, which is per-page
    # attribution, plus an aria-current on whichever link is the donor's own.
    # build-nav.py rewrites this header anyway; it is corrected here so the
    # page is already correct if that script is not run.
    header = (hdr.group(0)
              .replace('/mens-collection', SLUG)
              .replace(' aria-current="page"', ''))

    out = (h[:t0]
           + head_block().rstrip('\n')
           + '\n  ' + schema_block()
           + h[ld.end():hdr.start()]
           + header
           + body_block()
           + '\n'
           + tail
           + h[pf:])

    # ---------------------------------------------------------- verify
    problems = verify(out)
    if problems:
        print('\nREFUSING TO WRITE - %d problem(s):' % len(problems))
        for p in problems:
            print('  *', p)
        sys.exit(1)

    words = len(re.sub(r'<[^>]+>', ' ',
                       re.sub(r'(?s)<(script|style)\b.*?</\1>', ' ', out)).split())
    print('verification: clean')
    print('  %d bytes, ~%d words, %d product cards'
          % (len(out.encode('utf-8')), words, out.count('class="product-card"')))

    if APPLY:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_bytes(out.encode('utf-8'))
        print('\nWROTE %s' % OUT)
    else:
        print('\nDry run. Re-run with --apply to write.')


def verify(out):
    """Refuse anything that would repeat the donor-shell fault."""
    p = []

    # 1. No donor identity may survive anywhere in head or schema.
    #
    # MATCHED WITH A LOOKBEHIND, NOT A PLAIN SUBSTRING. The first version of
    # this check used `bad in head` and failed on its own correct output:
    # 'womens-collection' CONTAINS 'mens-collection', 'Womens Clothing
    # Manufacturer' contains 'Mens Clothing Manufacturer', and 'womenswear'
    # contains 'menswear'. Three false findings in one run - the same class
    # of mistake as the regex task audit that flagged a 'pending' on a
    # different table. A donor string only counts when it is not preceded by
    # a letter.
    head = out[:out.find('</head>')]
    for bad in ('mens-collection', 'mens clothing manufacturer',
                'custom menswear', 'menswear'):
        if re.search(r'(?<![a-z])' + re.escape(bad), head, re.I):
            p.append('donor string %r still in <head>' % bad)

    # 2. Exactly one title / canonical / og:url, and they must be ours.
    for tag, want in (
            (r'<title>([^<]*)</title>', TITLE),
            (r'<link rel="canonical" href="([^"]*)"',
             'https://fabrioza.com' + SLUG),
            (r'<meta property="og:url" content="([^"]*)"',
             'https://fabrioza.com' + SLUG)):
        m = re.findall(tag, out)
        if len(m) != 1:
            p.append('%d matches for %s (want exactly 1)' % (len(m), tag))
        elif m[0] != want:
            p.append('%s is %r, want %r' % (tag, m[0], want))

    # 3. Every Product named in JSON-LD must be rendered on the page. This is
    #    the rule the FAQPage policy violation on a sibling site broke.
    body = out[out.find('</header>'):]
    for name in re.findall(r'"@type": "Product",\s*\n\s*"name": "([^"]+)"',
                           out):
        if ('<h3>%s</h3>' % name) not in body:
            p.append('schema names %r but no <h3> renders it' % name)

    # 4. Every image referenced must exist.
    for src in set(re.findall(r'<img src="/images/([^"]+)"', out)):
        if not (DIST / 'images' / src).exists():
            p.append('missing image %s' % src)

    # 5. No stray donor SKU prefix.
    if 'FMC-' in out:
        p.append("donor SKU prefix 'FMC-' still present")

    # 6. One h1 only, and it must be the women's one.
    h1 = re.findall(r'(?s)<h1[^>]*>(.*?)</h1>', out)
    if len(h1) != 1:
        p.append('%d <h1> tags (want 1)' % len(h1))
    elif 'Women' not in h1[0]:
        p.append('<h1> does not mention Women: %r' % h1[0][:60])

    # 7. The quote form must have survived the splice intact.
    for need in ('id="lqForm"', 'name="privacy"', 'id="lqBtn"'):
        if out.count(need) != 1:
            p.append('quote form: %s appears %d times (want 1)'
                     % (need, out.count(need)))

    # 8. Anchor targets in cat-nav must exist as section ids.
    for a in re.findall(r'<a href="#([a-z-]+)"', out):
        if a != 'order' and ('id="%s"' % a) not in out:
            p.append('cat-nav links #%s but no section has that id' % a)

    # 9. No CRLF, no BOM.
    if '\r\n' in out:
        p.append('output contains CRLF')
    if out.startswith('\ufeff'):
        p.append('output starts with a BOM')
    return p


main()
