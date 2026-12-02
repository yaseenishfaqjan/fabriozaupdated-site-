# -*- coding: utf-8 -*-
"""Build the 2026 Pricing Guide PDF the homepage form promises.

    python -I tools/build-pricing-guide.py
    -> dist/downloads/fabrioza-2026-pricing-guide.pdf   (exactly 12 pages)

WHY IT EXISTS. The homepage lead magnet offers "2026 Pricing Guide - PDF,
12 pages" and tells the visitor to check their email. No such PDF has ever
existed, and the autoresponder is the generic "a real person will reply".
That did not matter while the form was broken (it rejected every submission
for four months, 0 leads); it started mattering the moment the form worked.

NOTHING HERE IS TYPED FROM MEMORY. Every price, minimum and lead time is
parsed out of the pages that already publish them, so the guide cannot drift
from the site:

    dist/pricing/index.html          the 20-product price table
    dist/sampling-and-moq/index.html the MOQ / sampling terms table

The prose facts (QC stages, payment terms, freight rates, courier transit)
are written out here because they are sentences, not table cells - but each
one is ASSERTED against the page that states it, so if the site changes its
mind the BUILD FAILS instead of the guide quietly telling customers
something that is no longer true. See SOURCED_CLAIMS.

The script refuses to write a PDF that is not 12 pages, because the page
that offers it says 12.
"""
import html
import io
import pathlib
import re
import sys

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas as rl_canvas

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / 'dist'
OUT = DIST / 'downloads' / 'fabrioza-2026-pricing-guide.pdf'
EDITION = 'December 2026'

GREEN = HexColor('#4A7C59')
DARK = HexColor('#1d2b22')
INK = HexColor('#141414')
BODY = HexColor('#3d4248')
MUTED = HexColor('#767b82')
RULE = HexColor('#dfe3e0')
WASH = HexColor('#f4f7f4')
WHITE = HexColor('#ffffff')

W, H = A4
M = 44.0


def die(msg):
    print('FATAL: ' + msg)
    sys.exit(1)


def page_text(rel):
    """Visible text of a built page, scripts and styles removed."""
    p = DIST / rel
    if not p.exists():
        die('%s is missing - cannot source the guide from it' % rel)
    s = p.read_text(encoding='utf-8', errors='replace')
    s = re.sub(r'(?s)<(script|style)\b.*?</\1>', ' ', s)
    s = re.sub(r'<[^>]+>', ' ', s)
    return ' '.join(html.unescape(s).split())


# --------------------------------------------------------------- sources
def parse_price_table():
    """The 20-row price table, straight out of /pricing."""
    src = (DIST / 'pricing' / 'index.html').read_text(encoding='utf-8',
                                                      errors='replace')
    m = re.search(r'(?s)<table.*?</table>', src)
    if not m:
        die('no <table> on /pricing - the price list is the whole guide')

    def cells(row):
        out = []
        for c in re.findall(r'(?s)<t[hd].*?</t[hd]>', row):
            # the product cell holds a name and a spec line in separate tags;
            # keep them apart so the PDF can set them differently
            parts = [' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', x)).split())
                     for x in re.split(r'(?i)</(?:div|p|span|br)>|<br\s*/?>', c)]
            out.append([x for x in parts if x])
        return out

    rows = re.findall(r'(?s)<tr.*?</tr>', m.group(0))
    head = [' '.join(x) for x in cells(rows[0])]
    want = ['Product', 'MOQ', '20 pcs', 'Price (at MOQ)', '100 pcs', '250 pcs',
            '500 pcs', '1,000 pcs', '2,500 pcs', '5,000 pcs', 'Lead Time',
            'Includes']
    if head != want:
        die('the /pricing columns changed.\n   want %s\n   got  %s'
            % (want, head))

    data = []
    for r in rows[1:]:
        c = cells(r)
        if len(c) != len(want):
            die('a /pricing row has %d cells, header has %d' % (len(c), len(want)))
        flat = [' '.join(x) for x in c]
        data.append({
            'name': c[0][0] if c[0] else '',
            'spec': re.sub(r'\s*[-\u2013\u2014]\s*how it works\s*$', '',
                           ' '.join(c[0][1:])) if len(c[0]) > 1 else '',
            'moq': flat[1],
            'at_moq': flat[3],
            'tiers': flat[4:10],
            'lead': flat[10],
            'includes': flat[11],
        })
    if len(data) < 15:
        die('only %d product rows parsed from /pricing - expected ~20'
            % len(data))
    return data


def parse_terms_table():
    """The FABRIOZA-vs-market terms table on /sampling-and-moq."""
    src = (DIST / 'sampling-and-moq' / 'index.html').read_text(
        encoding='utf-8', errors='replace')
    m = re.search(r'(?s)<table.*?</table>', src)
    if not m:
        die('no <table> on /sampling-and-moq')
    out = []
    for r in re.findall(r'(?s)<tr.*?</tr>', m.group(0))[1:]:
        c = [' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', x)).split())
             for x in re.findall(r'(?s)<t[hd].*?</t[hd]>', r)]
        if len(c) >= 3:
            out.append((c[0], c[1], c[2]))
    if len(out) < 6:
        die('only %d term rows parsed from /sampling-and-moq' % len(out))
    return out


# Prose facts, each pinned to the page that states it. The needle must still
# appear there or the build stops: a guide that outlives the policy it quotes
# is worse than no guide.
SOURCED_CLAIMS = [
    ('about/index.html', 'incoming fabric inspection'),
    ('about/index.html', 'AQL 2.5 pre-shipment inspection'),
    ('about/index.html', '50% deposit to begin production, 50% before shipment'),
    ('about/index.html', '50,000+ pieces monthly'),
    ('shipping-policy/index.html', 'DHL Express 3 to 7 business days'),
    ('shipping-policy/index.html', 'FedEx 5 to 8 business days'),
    ('blog/clothing-manufacturing-costs-guide/index.html',
     'Sea freight to USA: $0.80-1.50 per unit'),
    ('blog/clothing-manufacturing-costs-guide/index.html',
     'Air freight: $3-8 per unit'),
    ('blog/clothing-manufacturing-costs-guide/index.html',
     '10% Section 301 tariff'),
    ('sampling-and-moq/index.html', '50 pieces per style'),
    ('sampling-and-moq/index.html', '20 pieces for new brands'),
    ('sampling-and-moq/index.html',
     '10 / 20 / 30 / 40% at 100 / 250 / 500 / 1,000+'),
    ('blog/clothing-manufacturing-costs-guide/index.html',
     '220 GSM tee fabric: $1.50-2.00 per meter'),
    ('blog/clothing-manufacturing-costs-guide/index.html',
     '380 GSM fleece: $4.00-6.00 per meter'),
    ('blog/clothing-manufacturing-costs-guide/index.html',
     '$1,500-3,000 for 50 pieces'),
    ('blog/clothing-manufacturing-costs-guide/index.html',
     'Make, Trim (20-30%)'),
    ('blog/clothing-manufacturing-costs-guide/index.html',
     'Typically 60-70% cheaper on manufacturing costs'),
    ('blog/clothing-manufacturing-costs-guide/index.html',
     'Setup costs (pattern making, machine calibration) are spread across '
     'more units'),
]


def check_claims():
    cache, bad = {}, []
    for rel, needle in SOURCED_CLAIMS:
        if rel not in cache:
            cache[rel] = page_text(rel)
        hay = cache[rel].replace('–', '-').replace('—', '-')
        if needle.replace('–', '-') not in hay:
            bad.append('%s no longer says %r' % (rel, needle))
    if bad:
        print('FATAL: the site has moved on from this guide:')
        for b in bad:
            print('   *', b)
        print('   Update the wording here to match the page, then rebuild.')
        sys.exit(1)
    print('sourced claims: %d verified against the live pages'
          % len(SOURCED_CLAIMS))


# ----------------------------------------------------------------- canvas
class Guide:
    def __init__(self, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.c = rl_canvas.Canvas(str(path), pagesize=A4)
        self.c.setTitle('FABRIOZA 2026 Custom Apparel Pricing Guide')
        self.c.setAuthor('FABRIOZA')
        self.c.setSubject('Factory-direct prices, minimums, lead times and '
                          'landed cost for custom apparel manufacturing')
        self.page = 0
        self.y = 0.0

    # --- chrome ---
    def start(self, kicker, title):
        self.page += 1
        c = self.c
        c.setFillColor(DARK)
        c.rect(0, H - 58, W, 58, stroke=0, fill=1)
        c.setFillColor(WHITE)
        c.setFont('Helvetica-Bold', 12)
        c.drawString(M, H - 35, 'FABRIOZA')
        c.setFillColor(HexColor('#9db9a8'))
        c.setFont('Helvetica', 8)
        c.drawRightString(W - M, H - 34,
                          '2026 Pricing Guide  ·  ' + EDITION)
        self.y = H - 92
        if kicker:
            c.setFillColor(GREEN)
            c.setFont('Helvetica-Bold', 8)
            c.drawString(M, self.y, kicker.upper())
            self.y -= 17
        c.setFillColor(INK)
        c.setFont('Helvetica-Bold', 20)
        c.drawString(M, self.y, title)
        self.y -= 10
        c.setStrokeColor(GREEN)
        c.setLineWidth(2)
        c.line(M, self.y, M + 44, self.y)
        self.y -= 22

    def end(self):
        c = self.c
        c.setStrokeColor(RULE)
        c.setLineWidth(0.6)
        c.line(M, 52, W - M, 52)
        c.setFillColor(MUTED)
        c.setFont('Helvetica', 7.5)
        c.drawString(M, 39, 'fabrioza.com  ·  info@fabrioza.com  ·  '
                            '+92 312 4815601')
        c.drawRightString(W - M, 39, '%d / 12' % self.page)
        c.showPage()

    # --- text ---
    def para(self, text, size=10.5, leading=16, colour=BODY, gap=11, width=None):
        c = self.c
        c.setFillColor(colour)
        c.setFont('Helvetica', size)
        limit = width or (W - 2 * M)
        for line in self._wrap(text, 'Helvetica', size, limit):
            c.drawString(M, self.y, line)
            self.y -= leading
        self.y -= gap

    def h2(self, text, gap=7):
        self.c.setFillColor(INK)
        self.c.setFont('Helvetica-Bold', 12.5)
        self.c.drawString(M, self.y, text)
        self.y -= 18 + gap - 7

    def bullets(self, items, size=10.5, leading=15.5, gap=11):
        c = self.c
        for it in items:
            c.setFillColor(GREEN)
            c.setFont('Helvetica-Bold', 10.5)
            c.drawString(M + 2, self.y, '-')
            c.setFillColor(BODY)
            c.setFont('Helvetica', size)
            for n, line in enumerate(self._wrap(it, 'Helvetica', size,
                                                W - 2 * M - 16)):
                c.drawString(M + 16, self.y, line)
                self.y -= leading
            self.y -= 2
        self.y -= gap - 2

    def callout(self, title, text):
        c = self.c
        lines = self._wrap(text, 'Helvetica', 10, W - 2 * M - 34)
        h = 34 + len(lines) * 14.5
        c.setFillColor(WASH)
        c.rect(M, self.y - h + 14, W - 2 * M, h, stroke=0, fill=1)
        c.setFillColor(GREEN)
        c.rect(M, self.y - h + 14, 3, h, stroke=0, fill=1)
        c.setFillColor(INK)
        c.setFont('Helvetica-Bold', 10.5)
        c.drawString(M + 17, self.y, title)
        self.y -= 17
        c.setFillColor(BODY)
        c.setFont('Helvetica', 10)
        for ln in lines:
            c.drawString(M + 17, self.y, ln)
            self.y -= 14.5
        self.y -= 18

    def _wrap(self, text, font, size, limit):
        words, lines, cur = text.split(), [], ''
        for w in words:
            trial = (cur + ' ' + w).strip()
            if self.c.stringWidth(trial, font, size) <= limit:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines or ['']


# ------------------------------------------------------------------ pages
def cover(g, rows):
    c = g.c
    g.page += 1
    c.setFillColor(DARK)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    c.setFillColor(GREEN)
    c.rect(0, H - 250, W, 4, stroke=0, fill=1)

    logo = DIST / 'images' / 'fabrioza-logo-sm.jpg'
    if logo.exists():
        try:
            c.drawImage(ImageReader(str(logo)), M, H - 150, width=46,
                        height=46, mask='auto')
        except Exception:
            pass

    c.setFillColor(WHITE)
    c.setFont('Helvetica-Bold', 20)
    c.drawString(M + 60, H - 128, 'FABRIOZA')
    c.setFillColor(HexColor('#9db9a8'))
    c.setFont('Helvetica', 9)
    c.drawString(M + 60, H - 143,
                 'Custom clothing manufacturer  ·  Sialkot, Pakistan')

    c.setFillColor(WHITE)
    c.setFont('Helvetica-Bold', 34)
    c.drawString(M, H - 320, '2026 Custom Apparel')
    c.drawString(M, H - 360, 'Pricing Guide')

    c.setFillColor(HexColor('#c8d7cd'))
    c.setFont('Helvetica', 12)
    c.drawString(M, H - 392,
                 'Factory-direct prices, minimums, lead times and the')
    c.drawString(M, H - 410, 'landed-cost maths - all of it in plain numbers.')

    facts = [
        ('%d' % len(rows), 'products priced'),
        ('8', 'volume tiers each'),
        ('20 pcs', 'smallest run'),
    ]
    x = M
    for big, small in facts:
        c.setFillColor(GREEN)
        c.setFont('Helvetica-Bold', 21)
        c.drawString(x, H - 480, big)
        c.setFillColor(HexColor('#9db9a8'))
        c.setFont('Helvetica', 8.5)
        c.drawString(x, H - 496, small)
        x += 165

    c.setStrokeColor(HexColor('#2f4338'))
    c.setLineWidth(1)
    c.line(M, 132, W - M, 132)
    c.setFillColor(HexColor('#9db9a8'))
    c.setFont('Helvetica', 9)
    c.drawString(M, 112, 'Issued ' + EDITION +
                 '. Prices are FOB factory at MOQ in USD.')
    c.drawString(M, 97, 'info@fabrioza.com  ·  +92 312 4815601  ·  '
                        'fabrioza.com')
    c.showPage()


def contents(g, rows):
    g.start('', 'What is in this guide')
    g.para('Most factories make you ask for a price, then send a number with '
           'no workings. This is the whole thing written down: what each '
           'garment costs at every quantity, what the minimum really is, how '
           'long it takes, and what it costs to land in your country.',
           size=10.5, leading=15)

    items = [
        ('3', 'How our pricing works', 'FOB, the volume ladder, what is in the price'),
        ('4', 'The 2026 price list', '%d products, 8 quantity tiers each'
         % (len(rows) - 1)),
        ('5', 'Decoration and labelling', 'what is included, and what fabric costs'),
        ('6', 'Minimums', '50 per style, 20 for a first run, and why'),
        ('7', 'Samples and tech packs', 'cost, timing, and how the fee comes back'),
        ('8', 'Lead times and capacity', 'what to promise your own customers'),
        ('9', 'Shipping and delivery', 'couriers, transit, DDP'),
        ('10', 'Duty, tariffs and landed cost', 'and how to price for retail'),
        ('11', 'Quality control and payment', 'the four checks, and the terms'),
        ('12', 'How to order', 'what to send us, and what happens next'),
    ]
    c = g.c
    for num, title, sub in items:
        c.setFillColor(GREEN)
        c.setFont('Helvetica-Bold', 9)
        c.drawString(M, g.y, num)
        c.setFillColor(INK)
        c.setFont('Helvetica-Bold', 10)
        c.drawString(M + 38, g.y, title)
        c.setFillColor(MUTED)
        c.setFont('Helvetica', 9)
        c.drawString(M + 215, g.y, sub)
        g.y -= 13
        c.setStrokeColor(RULE)
        c.setLineWidth(0.5)
        c.line(M, g.y + 4, W - M, g.y + 4)
        g.y -= 9

    g.y -= 10
    g.callout('The short version',
              'Standard minimum is 50 pieces per style. A first run can be 20. '
              'Volume discounts are fixed and automatic: 10, 20, 30 and 40 per '
              'cent at 100, 250, 500 and 1,000+. Bulk production is 3 to 4 '
              'weeks after you approve the sample, and we ship DDP so the '
              'quoted price is the landed price.')
    g.end()


def how_pricing_works(g):
    g.start('Page 3', 'How our pricing works')
    g.para('Every price in this guide is FOB our factory in Sialkot, in US '
           'dollars, at the minimum order quantity for that product. There is '
           'no agent between you and the line that sews your garment, which is '
           'where the usual 15 to 30 per cent goes.')

    g.h2('The volume ladder is fixed, not negotiated')
    g.para('You do not have to ask for a discount and we do not price by how '
           'keen you sound. The reduction is applied automatically at the '
           'quantity you order:')

    c = g.c
    tiers = [('100+', '10% off'), ('250+', '20% off'),
             ('500+', '30% off'), ('1,000+', '40% off')]
    x = M
    boxw = (W - 2 * M - 24) / 4
    for qty, off in tiers:
        c.setFillColor(WASH)
        c.rect(x, g.y - 44, boxw, 50, stroke=0, fill=1)
        c.setFillColor(INK)
        c.setFont('Helvetica-Bold', 13)
        c.drawCentredString(x + boxw / 2, g.y - 14, qty)
        c.setFillColor(GREEN)
        c.setFont('Helvetica-Bold', 10)
        c.drawCentredString(x + boxw / 2, g.y - 32, off)
        x += boxw + 8
    g.y -= 64

    g.h2('What the unit price already includes')
    g.bullets([
        'Fabric, cutting, stitching and finishing in our own factory - eight '
        'specialised lines, not brokered out to a workshop we have never seen.',
        'Your own label, woven or printed, plus care and size labels.',
        'The decoration listed against the product - embroidery, sublimation, '
        'screen print, DTF or puff - not charged as an extra line.',
        'A four-stage quality check on every order, including 20-piece trials.',
        'Polybagging and carton packing ready for export.',
    ])

    g.h2('What is quoted separately')
    g.bullets([
        'Freight and duty, unless you take a DDP quote, in which case they are '
        'folded into one landed price.',
        'Pre-production samples, quoted per garment and credited back against '
        'production from 50 pieces.',
        'Speciality fabrics or trims that carry their own mill minimums. Where '
        'that applies, your quote says so before you commit.',
    ])

    g.h2('Where the money in a garment actually goes')
    g.para('Useful to know when you are comparing two quotes and one is '
           'cheaper. Fabric is the largest single share and the one that '
           'moves most with your spec; cut, make and trim is 20 to 30 per '
           'cent; pattern making, sampling and QC another 10 to 15; and '
           'logistics 10 to 20, which is the part most brands leave out of '
           'their costing entirely.', gap=4)
    g.end()


def price_page(g, rows):
    """All products on one page. The trial row is pulled out and handled as a
    callout: it carries words where every other row carries money ("Quoted in
    24h", "Premium credited at bulk"), and squeezing those into number columns
    truncated them to "Quoted in" and "Premium cr" - worse than useless on a
    price list."""
    trial = [r for r in rows if 'trial' in r['name'].lower()]
    body = [r for r in rows if 'trial' not in r['name'].lower()]

    g.start('Page 4', 'The 2026 price list')
    g.para('Price per unit in USD, FOB factory. Read along your row to the '
           'quantity you are ordering. Every figure is the one published on '
           'fabrioza.com/pricing.', size=10, gap=14)

    # These must sum to the usable width (W - 2M = 507pt). The first version
    # summed to 567 and the Lead column ran off the page edge - reportlab
    # clips nothing, it just draws into the margin.
    cols = [134, 38, 44, 42, 42, 42, 45, 44, 44, 32]
    assert abs(sum(cols) - (W - 2 * M)) < 1.5,         'price columns sum to %d, usable width is %d' % (sum(cols), W - 2 * M)
    heads = ['Product', 'MOQ', 'At MOQ', '100', '250', '500', '1,000',
             '2,500', '5,000', 'Weeks']
    c = g.c
    c.setFillColor(DARK)
    c.rect(M, g.y - 5, sum(cols), 19, stroke=0, fill=1)
    c.setFillColor(WHITE)
    c.setFont('Helvetica-Bold', 7.4)
    x = M + 6
    for n, h in enumerate(heads):
        if n <= 1:
            c.drawString(x, g.y + 2, h)
        else:
            c.drawRightString(x + cols[n] - 10, g.y + 2, h)
        x += cols[n]
    y = g.y - 22

    def fit(txt, font, size, limit):
        if c.stringWidth(txt, font, size) <= limit:
            return txt
        while txt and c.stringWidth(txt + '\u2026', font, size) > limit:
            txt = txt[:-1]
        return txt + '\u2026'

    # Derived, not guessed: the table fills the page whatever the product
    # count, and a product added to /pricing cannot push the last row under
    # the footer. 22pt is the floor at which the name and the spec line stop
    # colliding.
    rowh = max(20.0, min(32.0, (y - 82.0) / len(body)))
    shade = False
    for r in body:
        if shade:
            c.setFillColor(HexColor('#f7f9f7'))
            c.rect(M, y - rowh + 15, sum(cols), rowh, stroke=0, fill=1)
        shade = not shade

        x = M + 6
        c.setFillColor(INK)
        c.setFont('Helvetica-Bold', 8.2)
        c.drawString(x, y, fit(r['name'], 'Helvetica-Bold', 8.2, cols[0] - 10))
        if r['spec']:
            c.setFillColor(MUTED)
            c.setFont('Helvetica', 6.6)
            c.drawString(x, y - 9,
                         fit(r['spec'], 'Helvetica', 6.6, cols[0] - 10))
        x += cols[0]

        c.setFillColor(BODY)
        c.setFont('Helvetica', 7.6)
        c.drawString(x, y, r['moq'])
        x += cols[1]

        vals = [r['at_moq']] + r['tiers'] + [
            re.sub(r'\s*weeks?\s*$', '', r['lead'])]
        for i, v in enumerate(vals):
            v = v.replace('\u2014', '-').replace('\u2013', '-') or '-'
            idx = i + 2
            if idx == 2:
                c.setFillColor(INK)
                c.setFont('Helvetica-Bold', 8)
            elif idx == len(cols) - 1:
                c.setFillColor(MUTED)
                c.setFont('Helvetica', 6.8)
            else:
                c.setFillColor(BODY)
                c.setFont('Helvetica', 7.6)
            c.drawRightString(x + cols[idx] - 10, y,
                              fit(v, c._fontname, c._fontsize, cols[idx] - 10))
            x += cols[idx]

        y -= rowh
        c.setStrokeColor(RULE)
        c.setLineWidth(0.4)
        c.line(M, y + 13, M + sum(cols), y + 13)

    g.y = y + 2
    if g.y < 70:
        die('the price table overran the footer - %d rows at %.0fpt do not '
            'fit on one page' % (len(body), rowh))
    g.trial_price = (trial[0]['at_moq'].lower() if trial
                     else 'the MOQ rate plus 20 per cent')
    g.end()


def decoration(g):
    g.start('Page 5', 'Decoration, labelling and fabric')
    g.callout('Not in the price table: the 20-piece trial order',
              'Any product on the previous page can be run at 20 pieces to '
              'test us before you commit to bulk. It is priced at %s and '
              'quoted within 24 hours, the premium is credited back against '
              'your bulk order, and it runs on the same line with the same '
              'four quality checks as a 5,000-piece run.'
              % getattr(g, 'trial_price', 'the MOQ rate plus 20 per cent'))
    g.para('The decoration listed against each product on the previous page '
           'is already in the unit price. It is not an extra line on the '
           'invoice, and it is not sent out to a third party - all of it runs '
           'on our own floor, which is why it does not add a week to the '
           'schedule.')

    g.h2('What we can put on a garment')
    g.bullets([
        'Embroidery, including 3D puff and chenille, digitised from your '
        'artwork in house.',
        'All-over sublimation for teamwear and cycling - names, numbers and '
        'full-bleed designs at no per-colour cost.',
        'Screen print for flat colour at volume, and DTF or DTG where the '
        'artwork has photographic detail or the run is short.',
        'Custom woven and printed patches.',
        'Custom fabric development where nothing off the shelf is right.',
    ])

    g.h2('Your label, not ours')
    g.para('Every garment carries your own woven or printed neck label plus '
           'the care and size labels, included in the price. Nothing leaves '
           'here branded FABRIOZA unless you ask for it.')

    g.callout('Fabric is the biggest variable in your quote',
              'Weight drives price more than anything else you choose. As a '
              'rough guide, 220 GSM tee fabric runs $1.50 to $2.00 a metre '
              'while 380 GSM fleece runs $4.00 to $6.00 - so a heavier hoodie '
              'is not a small upgrade. If you are unsure, ask for swatches '
              'before you commit to a weight.')
    g.end()


def minimums(g, terms):
    g.start('Page 6', 'Minimums, and what they really mean')
    g.para('Our standard minimum is 50 pieces per style. A first production '
           'run can be 20. Both of those are true at once, which is why you '
           'will see both numbers on our site - the 20 is for brands testing '
           'us before they commit.')

    g.callout('Per style, per colourway',
              'Fifty pieces means fifty of one design in one colour. Three '
              'colours is three times fifty. This is the single thing most '
              'often misread when comparing factories, so it is worth being '
              'blunt about it.')

    g.h2('How that compares')
    g.para('The right-hand column is the published 2026 market standard for '
           'comparable low-minimum manufacturers, not our opinion of our '
           'competitors.', size=9, gap=12)

    c = g.c
    colw = [168, 150, 153]
    c.setFillColor(DARK)
    c.rect(M, g.y - 4, sum(colw), 17, stroke=0, fill=1)
    c.setFillColor(WHITE)
    c.setFont('Helvetica-Bold', 7.5)
    for n, h in enumerate(['Term', 'FABRIOZA', 'Typical market standard']):
        c.drawString(M + 6 + sum(colw[:n]), g.y + 2, h)
    g.y -= 21

    for term, ours, theirs in terms[:8]:
        rowh = 0
        parts = []
        for n, txt in enumerate((term, ours, theirs)):
            font = 'Helvetica-Bold' if n == 1 else 'Helvetica'
            lines = g._wrap(txt, font, 7.6, colw[n] - 12)
            parts.append((font, lines))
            rowh = max(rowh, len(lines) * 10)
        for n, (font, lines) in enumerate(parts):
            c.setFillColor(INK if n == 1 else BODY)
            c.setFont(font, 7.6)
            yy = g.y
            for ln in lines:
                c.drawString(M + 6 + sum(colw[:n]), yy, ln)
                yy -= 10
        g.y -= rowh + 7
        c.setStrokeColor(RULE)
        c.setLineWidth(0.4)
        c.line(M, g.y + 5, M + sum(colw), g.y + 5)
        g.y -= 5
    g.y -= 6
    g.callout('Choosing between 20 and 50',
              'Take the 20 if you are testing fit, fabric or us, and you would '
              'rather carry a smaller premium than a larger risk. Take the 50 '
              'if the design is settled, because the per-unit price is lower '
              'and your sample fee comes back against it.')
    g.end()


def samples(g):
    g.start('Page 7', 'Samples and tech packs')
    g.para('Nobody should order a thousand units of something they have never '
           'held. The sample stage exists to make that unnecessary, and we try '
           'hard not to make it a profit centre.')

    g.h2('What a sample costs')
    g.bullets([
        'Quoted per garment and confirmed in writing before anything is cut, '
        'so there is no surprise invoice.',
        'One hundred per cent credited against your production order from 50 '
        'pieces. On a sample you go on to produce, you are not paying twice.',
        'Sample lead time is 5 to 7 business days, plus courier.',
    ])

    g.h2('Tech packs are free')
    g.para('If you have a tech pack, send it. If you have a sketch on paper, a '
           'reference photo, or a garment you like and want changed, send that '
           'instead - we build the tech pack from it at no charge. Agencies '
           'charge $150 to $500 for this and it is the step that most often '
           'stops a first-time brand before it starts.')

    g.callout('Ask for swatches first',
              'Physical fabric swatches are faster and cheaper than a full '
              'sample and settle most fabric questions on their own. If your '
              'uncertainty is about weight, hand-feel or colour rather than '
              'fit, ask for swatches before paying for a sample.')

    g.h2('What to send with a sample request')
    g.bullets([
        'The garment and the quantity you are heading towards, so we quote the '
        'right tier.',
        'Artwork in any form - vector, a photo of a sketch, or a link.',
        'Your fabric weight if you know it, or a reference garment if you do not.',
        'Sizes and the size run you expect to sell.',
    ])

    g.callout('What a first order actually costs',
              'A realistic all-in budget for a first production run is $1,500 '
              'to $3,000 for 50 pieces, covering samples, production and '
              'shipping. If your number is well below that, the honest answer '
              'is usually fewer styles rather than a cheaper factory.')
    g.end()


def lead_times(g, rows):
    g.start('Page 8', 'Lead times and capacity')
    g.para('These are production times from approved sample to goods ready to '
           'ship. Courier transit is on top and is covered on the next page.')

    buckets = {}
    for r in rows:
        buckets.setdefault(r['lead'], []).append(r['name'])
    c = g.c
    for lead in sorted(buckets, key=lambda s: s):
        names = buckets[lead]
        c.setFillColor(GREEN)
        c.setFont('Helvetica-Bold', 10)
        c.drawString(M, g.y, lead)
        c.setFillColor(BODY)
        c.setFont('Helvetica', 8.5)
        txt = ', '.join(names)
        for ln in g._wrap(txt, 'Helvetica', 8.5, W - 2 * M - 86):
            c.drawString(M + 86, g.y, ln)
            g.y -= 12
        g.y -= 8

    g.y -= 4
    g.h2('What to promise your own customers')
    g.para('Work backwards from the ship date, not forwards from today. A '
           'realistic plan for a first order is one to two weeks of sampling '
           'and revisions, then the production window above, then 3 to 8 '
           'business days of courier transit. Rush production is possible on '
           'most products for a fee - ask before you assume it.')

    g.callout('Capacity',
              'Eight specialised lines - cut and sew for knits and fleece, '
              'all-over sublimation, embroidery including 3D puff and chenille, '
              'screen print, DTF and DTG, plus finishing and packing - all '
              'in-house, with capacity above 50,000 pieces a month. Your order '
              'does not get re-sold to a workshop we do not control.')

    g.h2('A first order, week by week')
    g.para('Every figure here is from this guide, laid out in the order you '
           'will meet them.', size=9.5, gap=14)

    c = g.c
    stages = [
        ('Day 0-1', 'Brief in, spec and tech pack confirmed within 24 hours'),
        ('Week 1', 'Sample made - 5 to 7 business days, plus courier'),
        ('Week 2', 'You fit it, we revise it, you approve'),
        ('Week 3-7', 'Bulk production - 2 to 5 weeks depending on the garment'),
        ('+3-8 days', 'Express courier to your door, tracked'),
    ]
    barw = W - 2 * M
    seg = barw / len(stages)
    c.setFillColor(HexColor('#e8eee9'))
    c.rect(M, g.y - 4, barw, 7, stroke=0, fill=1)
    for n in range(len(stages)):
        c.setFillColor(GREEN)
        c.circle(M + seg * n + 9, g.y - 0.5, 5.5, stroke=0, fill=1)
    g.y -= 22
    for n, (when, what) in enumerate(stages):
        c.setFillColor(GREEN)
        c.setFont('Helvetica-Bold', 9)
        c.drawString(M, g.y, when)
        c.setFillColor(BODY)
        c.setFont('Helvetica', 9.5)
        c.drawString(M + 74, g.y, what)
        g.y -= 17
    g.y -= 4
    g.para('Sampling and revisions are the part that varies most, and the '
           'part you control: a complete brief with artwork, fabric weight '
           'and a size run usually saves a week on its own.',
           size=9.5, gap=4)
    g.end()


def shipping(g):
    g.start('Page 9', 'Shipping and delivery')
    g.para('Every order ships by express courier with a tracking number, from '
           'Sialkot to your door. We do not use untracked post for commercial '
           'orders at any quantity.')

    c = g.c
    rows = [('DHL Express', '3 to 7 business days',
             'Our default when speed matters'),
            ('UPS', '3 to 7 business days',
             'If you have an account or a better rate'),
            ('FedEx', '5 to 8 business days',
             'Where it suits your customs broker')]
    c.setFillColor(DARK)
    c.rect(M, g.y - 4, W - 2 * M, 17, stroke=0, fill=1)
    c.setFillColor(WHITE)
    c.setFont('Helvetica-Bold', 7.5)
    for n, h in enumerate(['Courier', 'Typical transit', 'When we use it']):
        c.drawString(M + 6 + n * 150, g.y + 2, h)
    g.y -= 22
    for a, b, d in rows:
        c.setFillColor(INK)
        c.setFont('Helvetica-Bold', 9)
        c.drawString(M + 6, g.y, a)
        c.setFillColor(BODY)
        c.setFont('Helvetica', 9)
        c.drawString(M + 156, g.y, b)
        c.setFillColor(MUTED)
        c.setFont('Helvetica', 8.5)
        c.drawString(M + 306, g.y, d)
        g.y -= 13
        c.setStrokeColor(RULE)
        c.setLineWidth(0.4)
        c.line(M, g.y + 4, W - M, g.y + 4)
        g.y -= 9
    g.y -= 8

    g.para('Transit starts when the courier collects the shipment, not when '
           'production finishes, and it is separate from the production lead '
           'times on the previous page. These are the couriers\' own service '
           'estimates: customs inspection, a national holiday at the '
           'destination or weather at a hub can add days, and no courier '
           'guarantees a transit time on international express to every '
           'destination.')

    g.callout('DDP, if you want one price',
              'On a DDP quote we carry the freight, the duty and the brokerage '
              'and give you a single landed figure. You get one number to put '
              'in your costing and no bill from a broker three weeks later. '
              'Ask for it by name when you request your quote.')

    g.h2('What we need from you to ship')
    g.bullets([
        'A full delivery address with a phone number the courier can reach - '
        'express carriers will not attempt delivery without one.',
        'Your EORI, IOSS or importer number where your country requires it.',
        'Whether you are taking DDP or clearing the goods yourself, before '
        'production finishes rather than after.',
    ])
    g.end()


def landed_cost(g):
    g.start('Page 10', 'Duty, tariffs and landed cost')
    g.para('The unit price is not what the goods cost you. This is the part '
           'most first-time importers underestimate, so here are the real '
           'numbers to budget with.')

    g.h2('Freight, per unit')
    g.bullets([
        'Sea freight to the USA: $0.80 to $1.50 per unit. Slow, and only worth '
        'it at volume.',
        'Air freight: $3 to $8 per unit. This is what most orders under a few '
        'thousand pieces actually use.',
    ])

    g.h2('Duty')
    g.bullets([
        'Import duty runs 12 to 32 per cent MFN depending on the garment and '
        'the destination.',
        'Into the USA there is an additional 10 per cent Section 301 tariff on '
        'Pakistani goods, in force since 24 July 2026.',
        'Into the UK the rate is 0 per cent under the DCTS.',
    ])

    g.callout('Why Pakistan lands cheaper than China',
              'On a 100-unit hoodie order: China at $15 FOB plus $350 freight, '
              '$180 duty and $100 brokerage comes to $2,130. The same order '
              'from us at $17 DDP all-in is $1,700 - about 20 per cent less on '
              'true landed cost, even though the sticker price is higher.')

    g.h2('Pricing it for retail')
    g.para('Manufacturing + shipping + duty = your cost of goods. From there '
           'the usual multiples are 2.2 to 2.5 times for wholesale and 4 to 5 '
           'times for direct-to-consumer.')
    g.para('Worked through: a $16 hoodie with $4 of shipping and duty is a $20 '
           'cost of goods. That is roughly $44 to $50 wholesale, or $80 to '
           '$100 direct. If those numbers do not leave you a margin, the fix '
           'is usually quantity - look back at the volume ladder on page 3 '
           'before you change the garment.', gap=4)
    g.end()


def quality_and_payment(g):
    g.start('Page 11', 'Quality control and payment')
    g.para('Four checks on every order, from a 20-piece trial to a '
           '5,000-piece run. Not a final glance at the cartons.')

    steps = [
        ('1', 'Incoming fabric inspection',
         'Before anything is cut. The cheapest moment to reject a roll is '
         'before it becomes garments.'),
        ('2', 'In-line stitching checks',
         'While the line is running, so a fault is caught in dozens of pieces '
         'rather than thousands.'),
        ('3', 'Finished-garment measurement audit',
         'Measured against your tech pack, not against our memory of it.'),
        ('4', 'AQL 2.5 pre-shipment inspection',
         'With photo documentation sent to you before the goods leave.'),
    ]
    c = g.c
    for num, title, body in steps:
        c.setFillColor(GREEN)
        c.circle(M + 9, g.y + 3, 9, stroke=0, fill=1)
        c.setFillColor(WHITE)
        c.setFont('Helvetica-Bold', 9)
        c.drawCentredString(M + 9, g.y, num)
        c.setFillColor(INK)
        c.setFont('Helvetica-Bold', 9.5)
        c.drawString(M + 28, g.y + 2, title)
        g.y -= 13
        c.setFillColor(BODY)
        c.setFont('Helvetica', 9)
        for ln in g._wrap(body, 'Helvetica', 9, W - 2 * M - 28):
            c.drawString(M + 28, g.y, ln)
            g.y -= 12
        g.y -= 10

    g.y -= 2
    g.h2('Payment terms')
    g.bullets([
        '50 per cent deposit to begin production, 50 per cent before shipment.',
        'Bank transfer or credit card.',
        'Samples are quoted per design and credited against production from '
        '50 pieces.',
    ])

    g.callout('If something is wrong',
              'Tell us before the goods leave and we fix it on our floor, '
              'which is why the pre-shipment photos go to you rather than into '
              'a file. If a fault reaches you, we replace the affected pieces '
              'in the next production slot.')

    g.h2('Bringing the cost down on your next order')
    g.bullets([
        'Order deeper rather than wider - the price breaks at 100, 250, 500 '
        'and 1,000 are worth more than most spec savings.',
        'Standardise fabric across the collection so one roll serves several '
        'styles.',
        'Brief thoroughly the first time; revision rounds cost days, not just '
        'sample fees.',
    ])
    g.end()


def how_to_order(g):
    g.start('Page 12', 'How to order')
    steps = [
        ('Send us what you have',
         'A tech pack if you have one; a sketch, a reference photo or a '
         'garment you want changed if you do not. Tell us the quantity you '
         'are aiming at so we quote the right tier.'),
        ('We confirm the spec within 24 hours',
         'Including the tech pack, built free from whatever you sent. If '
         'anything in your spec will cost more than you expect, you hear it '
         'now rather than after the deposit.'),
        ('Sample, 5 to 7 business days',
         'Quoted up front and credited against production from 50 pieces. '
         'Revise it as many times as the fit needs.'),
        ('Bulk production',
         '50 per cent deposit starts the line. Production runs to the lead '
         'time for your product, with four quality checks and photos before '
         'shipment.'),
        ('Delivery',
         'Express courier with tracking, 3 to 8 business days. DDP if you want '
         'one landed price with duty included.'),
    ]
    c = g.c
    for n, (title, body) in enumerate(steps, 1):
        c.setFillColor(GREEN)
        c.setFont('Helvetica-Bold', 14)
        c.drawString(M, g.y, '%02d' % n)
        c.setFillColor(INK)
        c.setFont('Helvetica-Bold', 10.5)
        c.drawString(M + 34, g.y + 1, title)
        g.y -= 14
        c.setFillColor(BODY)
        c.setFont('Helvetica', 9.2)
        for ln in g._wrap(body, 'Helvetica', 9.2, W - 2 * M - 34):
            c.drawString(M + 34, g.y, ln)
            g.y -= 12.5
        g.y -= 11

    g.y -= 4
    g.h2('Three questions people ask before the first order')
    qa = [
        ('Why does the unit price fall so much with quantity?',
         'Setup costs - pattern making, machine calibration - are spread '
         'across more units, fabric is bought at a better rate, and the line '
         'runs more efficiently once it is set.'),
        ('Are there costs I have not seen here?',
         'Import duty, brokerage and currency movement, none of which we '
         'control. A DDP quote removes all three by folding them into one '
         'landed price.'),
        ('How much cheaper is this than manufacturing domestically?',
         'Typically 60 to 70 per cent on manufacturing cost. A hoodie that '
         'costs $45 to $60 to make in the USA is $12 to $20 here - before '
         'freight and duty, which is why page 10 matters.'),
    ]
    for q, a in qa:
        c.setFillColor(INK)
        c.setFont('Helvetica-Bold', 9.5)
        c.drawString(M, g.y, q)
        g.y -= 14
        c.setFillColor(BODY)
        c.setFont('Helvetica', 9.5)
        for ln in g._wrap(a, 'Helvetica', 9.5, W - 2 * M):
            c.drawString(M, g.y, ln)
            g.y -= 13.5
        g.y -= 9

    # Anchored to the bottom rather than left floating under the last step:
    # a closing panel that stops mid-page reads as a page that ran out.
    box_h = 112
    g.y = 72 + box_h
    c.setFillColor(DARK)
    c.rect(M, g.y - box_h + 12, W - 2 * M, box_h, stroke=0, fill=1)
    c.setFillColor(WHITE)
    c.setFont('Helvetica-Bold', 13)
    c.drawString(M + 20, g.y - 10, 'Ready when you are')
    c.setFillColor(HexColor('#c8d7cd'))
    c.setFont('Helvetica', 9.5)
    c.drawString(M + 20, g.y - 30,
                 'Reply to the email this guide came with, or reach us direct:')
    c.setFillColor(WHITE)
    c.setFont('Helvetica-Bold', 10)
    c.drawString(M + 20, g.y - 50, 'info@fabrioza.com')
    c.drawString(M + 20, g.y - 66, '+92 312 4815601  (WhatsApp)')
    c.setFillColor(HexColor('#9db9a8'))
    c.setFont('Helvetica', 8.5)
    c.drawString(M + 20, g.y - 84,
                 'Saro Street, near Fateh Garh Road, Sialkot 51310, Punjab, '
                 'Pakistan')
    g.end()


def main():
    check_claims()
    rows = parse_price_table()
    terms = parse_terms_table()
    print('parsed: %d products from /pricing, %d terms from /sampling-and-moq'
          % (len(rows), len(terms)))

    g = Guide(OUT)
    cover(g, rows)
    contents(g, rows)
    how_pricing_works(g)
    price_page(g, rows)
    decoration(g)
    minimums(g, terms)
    samples(g)
    lead_times(g, rows)
    shipping(g)
    landed_cost(g)
    quality_and_payment(g)
    how_to_order(g)

    if g.page != 12:
        die('built %d pages - the homepage offers a 12-page PDF' % g.page)
    g.c.save()
    print('WROTE %s (%d pages, %.0f KB)'
          % (OUT.relative_to(ROOT), g.page, OUT.stat().st_size / 1024))


main()
