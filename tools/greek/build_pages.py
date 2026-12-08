# -*- coding: utf-8 -*-
"""Build the Greek division pages.

PUBLISHED pages carry NO organization name, letters, crest or colourway.
FABRIOZA holds no Greek licence; a page that sells 'Delta Sigma Theta hoodies'
is a trademark problem. The nine collection pages went PUBLIC on 8 Dec 2026 on
the owner's instruction. They use each organization's NAME descriptively, carry
a non-affiliation notice, publish no marks and no colour hex, and claim no
licence. may_publish_branded is still False and qa.py fails the build if any of
that slips.

Claims are copied from what the live site already says (ISO 9001, amfori BSCI,
OEKO-TEX, GOTS, MOQ 50 / 20 for new brands, quote in 24h). Nothing new is
invented here, and production lead time is deliberately left to the quote.
"""
import sys, pathlib, json
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from page import page
from registry import build as build_orgs
from org_editorial import ORG_EDIT
from catalogue import CATALOGUE

ROOT = pathlib.Path(r"C:/Users/PCL/Downloads/fabrioza-deployment-v3")
ORGS = build_orgs()
CATS = {}
for p in CATALOGUE: CATS.setdefault(p["category"], []).append(p)
CAT_LABEL = {"outerwear":"Outerwear &amp; jackets","fleece":"Fleece &amp; hoodies",
  "tops":"T-shirts &amp; polos","jerseys":"Jerseys","sets":"Matching sets",
  "accessories":"Accessories","headwear":"Headwear","bags":"Bags"}

def cards(prods):
    out = ['<div class="g-grid">']
    IMGDIR = ROOT/"dist"/"images"/"greek"
    for p in prods:
        card = f'{p["slug"]}-card.webp'; lg = f'{p["slug"]}-lg.webp'
        img = f'/images/greek/{card}' if (IMGDIR/card).exists() else None
        gsm = f'{min(p["gsm_options"])}&ndash;{max(p["gsm_options"])} GSM' if p["gsm_options"] else p["base_fabric"]
        thumb = (f'<img src="{img}" srcset="/images/greek/{card} 640w, /images/greek/{lg} 1400w"'
                 f' sizes="(max-width:700px) 90vw, 230px"'
                 f' alt="{p["name"]} blank sample, FABRIOZA custom manufacturing"'
                 f' loading="lazy" decoding="async" width="640" height="794">') if img else (
                 '<div style="aspect-ratio:4/5;background:#ECECE8;display:flex;align-items:center;'
                 'justify-content:center;color:#5F6663;font-size:.78rem;text-align:center;padding:12px">'
                 'Photography<br>in production</div>')
        out.append(
          f'<div class="g-card">{thumb}'
          f'<div class="b"><div class="sku">{p["sku"]}</div><h3>{p["name"]}</h3>'
          f'<p>{p["base_fabric"]} &middot; {gsm}<br>MOQ {p["moq"]} &middot; sample from {p["sample_moq"]}</p></div></div>')
    out.append('</div>')
    return "\n".join(out)

FOOT = """
<h2>What we do not do</h2>
<div class="g-warn"><strong>FABRIOZA is a manufacturer, not a licensed Greek vendor.</strong>
We hold no licence from any NPHC organization, and we do not sell finished goods bearing a
fraternity or sorority's name, letters, crest or seal. Where your order carries protected
marks, the licence must be held by you &mdash; we manufacture to your authorised artwork and
your licensor's specification. If you are not sure whether your programme needs a licence,
ask your organization's licensing office before you ask us for a price.</div>
"""

CAPS = """
<h2>What the factory actually runs</h2>
<p>Everything below is standing capability on the same floor that makes our teamwear and
private-label programmes &mdash; not a new line opened for this page.</p>
<div class="g-two">
<div><h3>Decoration</h3>
<p><span class="g-pill">Flat embroidery</span><span class="g-pill">3D puff</span>
<span class="g-pill">Chenille patch</span><span class="g-pill">Tackle twill</span>
<span class="g-pill">Screen print</span><span class="g-pill">DTG</span>
<span class="g-pill">Sublimation</span><span class="g-pill">Heat transfer</span>
<span class="g-pill">Woven &amp; leather patches</span></p></div>
<div><h3>Construction</h3>
<p><span class="g-pill">Melton wool bodies</span><span class="g-pill">Leather sleeves</span>
<span class="g-pill">Satin &amp; quilted linings</span><span class="g-pill">Rib tipping to your colours</span>
<span class="g-pill">Loopback fleece to 450 GSM</span><span class="g-pill">Cut-and-sew panelling</span>
<span class="g-pill">Custom labels &amp; packaging</span></p></div>
</div>
<p>Compliance on file: <strong>ISO 9001</strong>, <strong>amfori BSCI</strong>,
<strong>OEKO-TEX</strong> and <strong>GOTS</strong> &mdash; the same certifications listed
across the rest of this site. Fabric weights and compositions are in the
<a href="/fabric-library">fabric library</a>.</p>
"""

def main():
    built = []

    # ---------- 1. hub ----------
    ORG_LINKS = ('<div class="g-two">' + "".join(
        f'<a class="g-pill" href="/greek-apparel/collections/{o["slug"]}">'
        f'{o["name"].split(" Fraternity")[0].split(" Sorority")[0]}</a>'
        for o in ORGS) + "</div>")
    body = f"""
<p class="lede" style="font-size:1.1rem">FABRIOZA manufactures custom Greek-life apparel for
licensed brands, retailers and chapters &mdash; satin line jackets, wool varsity, heavyweight
fleece, jerseys and headwear, decorated to your artwork and cut to your spec. We are the
factory behind the label, not a storefront.</p>

<div class="g-note"><strong>Two ways people buy from us.</strong> If you hold a licence,
we are your production partner &mdash; see <a href="/greek-apparel/wholesale-manufacturing">wholesale
manufacturing</a>. If you are a chapter ordering your own apparel, start at
<a href="/greek-apparel/chapter-bulk-orders">chapter bulk orders</a>.</p>

<h2>The range</h2>
<p>Twenty-four core garment models, all made to order. Blanks shown are our standard
construction in a neutral colourway; your colours, trims and decoration are specified at quote.</p>
{cards([p for p in CATALOGUE if p["category"] in ("outerwear","fleece")][:8])}
<p><a href="/greek-apparel/products">See all 24 garment models &rarr;</a></p>
{CAPS}

<h2>Organizations our customers order for</h2>
<p>One page per National Pan-Hellenic Council organization, covering what chapters of each
usually order and how we build it. FABRIOZA is not affiliated with or licensed by any of
them &mdash; each page says so, and each points at that organization&rsquo;s own vendor
programme.</p>
{ORG_LINKS}

<h2>How an order runs</h2>
<ol>
<li><strong>Send the brief.</strong> Garment, quantity, size split, artwork, deadline.</li>
<li><strong>Quote in 24 hours.</strong> Unit price, landed cost, lead time.</li>
<li><strong>Sample.</strong> From 20 pieces, or a single pre-production sample in 4 days.</li>
<li><strong>You approve.</strong> Nothing goes into bulk until the sample is signed off.</li>
<li><strong>Production and shipping.</strong> DDP available.</li>
</ol>
{FOOT}
"""
    built.append(("greek-apparel", page(
      slug="greek-apparel",
      title="Custom Greek Life Apparel Manufacturer | Fraternity &amp; Sorority | FABRIOZA",
      desc="Custom Greek-life apparel manufacturing for licensed brands, retailers and chapters. Satin line jackets, wool varsity, heavyweight fleece, jerseys. MOQ from 50, quote in 24 hours.",
      h1="Your Letters. Your Legacy. Our Craftsmanship.",
      tag="B2B manufacturing &middot; fraternity &amp; sorority apparel",
      meta_bits=["24 garment models","MOQ from 50","Quote in 24 hours","ISO 9001 &amp; amfori BSCI"],
      crumb="Greek Life Apparel",
      cta_h="Request a Bulk Quote", cta_p="Send your garment, quantities and artwork &mdash; priced within one working day.",
      cta_btn="Request Bulk Quote",
      body=body,
      schema={"@context":"https://schema.org","@graph":[
        {"@type":"WebPage","@id":"https://fabrioza.com/greek-apparel#webpage",
         "url":"https://fabrioza.com/greek-apparel",
         "name":"Custom Greek Life Apparel Manufacturer | FABRIOZA"},
        {"@type":"Service","name":"Custom Greek Life Apparel Manufacturing",
         "provider":{"@type":"Organization","name":"FABRIOZA","url":"https://fabrioza.com"},
         "serviceType":"Custom apparel manufacturing",
         "areaServed":{"@type":"Country","name":"United States"}}]})))

    # ---------- 2. full catalogue ----------
    secs = []
    for cat in ["outerwear","fleece","tops","jerseys","sets","headwear","bags","accessories"]:
        secs.append(f"<h2>{CAT_LABEL[cat]}</h2>\n{cards(CATS[cat])}")
    body = f"""
<p class="lede" style="font-size:1.1rem">Every garment model FABRIOZA runs for Greek-life
programmes, with base fabric, weight and minimum. Images are our standard construction in a
neutral colourway &mdash; blanks, no decoration &mdash; so you can judge the make before you
talk about artwork.</p>
<div class="g-note">Prices are not published. Every model is quoted against your quantity,
colours, decoration and destination, and we reply within one working day.</div>
{"".join(secs)}
{FOOT}
"""
    built.append(("greek-apparel/products", page(
      slug="greek-apparel/products",
      title="Greek Apparel Product Range &mdash; 24 Garment Models | FABRIOZA",
      desc="All 24 Greek-life garment models FABRIOZA manufactures: satin line jackets, wool varsity, heavyweight fleece, jerseys, tracksuits, stoles, caps and patches. Fabric, GSM and MOQ for each.",
      h1="Greek Apparel Product Range",
      tag="24 garment models &middot; made to order",
      meta_bits=["24 models","8 categories","MOQ from 50","Sample from 20"],
      crumb="Product Range", cta_h="Price This Range",
      cta_p="Tell us the models and quantities and we price the whole programme in one quote.",
      cta_btn="Request a Quote", body=body)))

    # ---------- 3. wholesale ----------
    body = f"""
<p class="lede" style="font-size:1.1rem">If you hold a licence from an NPHC organization,
you do not need another storefront competing with you. You need a factory that can hold a
spec, hit a colour and repeat an order. That is what we are.</p>
<h2>What we take on</h2>
<ul>
<li><strong>OEM production</strong> to your tech pack, your grading, your trims.</li>
<li><strong>Private label</strong> &mdash; your woven labels, hangtags, polybags, cartons.</li>
<li><strong>Repeat programmes</strong> with the pattern and colour standard held on file.</li>
<li><strong>Development</strong> &mdash; we pattern from a sketch or a sample garment.</li>
</ul>
<div class="g-note"><strong>Licence stays with you.</strong> We manufacture to artwork you
are authorised to use. We do not apply for licences, do not hold them, and do not sell your
licensed product to anyone else.</div>
{CAPS}
<h2>Confidentiality</h2>
<p>NDAs signed before development starts. Your patterns, tech packs and artwork are not shown
to other customers and are not used in our own marketing without written permission.</p>
{FOOT}
"""
    built.append(("greek-apparel/wholesale-manufacturing", page(
      slug="greek-apparel/wholesale-manufacturing",
      title="Greek Apparel Wholesale Manufacturing &amp; OEM | FABRIOZA",
      desc="OEM and private-label manufacturing for licensed Greek apparel brands and retailers. Your tech pack, your labels, your licence. NDA, sampling from 20, ISO 9001 and amfori BSCI.",
      h1="Wholesale &amp; OEM Manufacturing",
      tag="For licensed brands, retailers and distributors",
      meta_bits=["OEM &amp; private label","NDA on request","Custom labelling","Repeat programmes"],
      crumb="Wholesale Manufacturing", cta_h="Start a Production Conversation",
      cta_p="Send a tech pack or a sample garment and we come back with a costed proposal.",
      cta_btn="Request Wholesale Pricing", body=body)))

    # ---------- 4. chapter orders ----------
    body = f"""
<p class="lede" style="font-size:1.1rem">Chapter orders are a different job from a wholesale
programme: one size run, mixed sizes, a roster of names, and a date you cannot move. We quote
them as their own thing.</p>
<h2>How it works</h2>
<ol>
<li><strong>Pick the garment.</strong> Anything in the <a href="/greek-apparel/products">range</a>.</li>
<li><strong>Send your roster.</strong> A spreadsheet of names, sizes and numbers is fine.</li>
<li><strong>Approve a sample.</strong> From 20 pieces, or one pre-production sample in 4 days.</li>
<li><strong>We produce and ship.</strong> DDP available to the US.</li>
</ol>
<div class="g-note"><strong>Order early for a dated event.</strong> Homecoming, Founders' Day,
probate, graduation and conference orders all land in the same few weeks. Build in time for
sampling and approval before the date, not after it.</div>
<h2>Minimums</h2>
<p>MOQ is 50 pieces per style, and 20 for new brands and for sample runs. Mixed sizes count
toward the minimum; mixed <em>styles</em> do not, because each style is its own cut.</p>
{CAPS}
{FOOT}
"""
    built.append(("greek-apparel/chapter-bulk-orders", page(
      slug="greek-apparel/chapter-bulk-orders",
      title="Chapter Bulk Apparel Orders &mdash; Fraternity &amp; Sorority | FABRIOZA",
      desc="Bulk apparel orders for fraternity and sorority chapters: jackets, hoodies, jerseys and stoles. Roster sizing, sample from 20, MOQ 50 per style, quote in 24 hours.",
      h1="Chapter Bulk Orders",
      tag="For chapters, alumni chapters and councils",
      meta_bits=["MOQ 50 per style","Roster sizing","Sample from 20","Quote in 24 hours"],
      crumb="Chapter Bulk Orders", cta_h="Quote My Chapter Order",
      cta_p="Send the garment, the roster size and your event date.",
      cta_btn="Get a Chapter Quote", body=body)))

    # ---------- 5. nine collection pages, PUBLIC (owner's decision, 8 Dec 2026) ----------
    # These went public on the owner's instruction. PUBLIC IS NOT LICENSED.
    # Hard rules, enforced by qa.py:
    #   - the organization's NAME only; never its letters, crest, shield or seal
    #   - no sentence claiming FABRIOZA is a licensed/official/approved vendor
    #   - a non-affiliation notice on every page
    #   - no colour hex published; colour NAMES only, and only where the
    #     organization's own site stated them
    #   - founding facts only where fact_verification == 'confirmed_official_site'
    for o in ORGS:
        ed  = ORG_EDIT[o["id"]]
        nm  = o["name"]
        short = nm.split(" Fraternity")[0].split(" Sorority")[0]
        confirmed = o["fact_verification"] == "confirmed_official_site"
        cols_ok   = o["colour_name_verification"] == "colour_names_confirmed"

        rows = []
        if confirmed:
            rows.append(f'<tr><td><strong>Founded</strong></td><td>{o["founded_year"]}, '
                        f'{o["founding_institution"]}</td></tr>')
        rows.append(f'<tr><td><strong>Council</strong></td><td>{o["council"]}</td></tr>')
        if cols_ok:
            rows.append('<tr><td><strong>Official colours</strong></td><td>'
                        + " and ".join(o["official_color_names"])
                        + ' <span class="sku">as published by the organization</span></td></tr>')
        rows.append(f'<tr><td><strong>Official website</strong></td><td>'
                    f'<a href="{o["official_website"]}" rel="nofollow noopener" target="_blank">'
                    f'{o["official_website"].replace("https://","")}</a></td></tr>')
        if confirmed:
            rows.append(f'<tr><td><strong>Source for the above</strong></td><td>'
                        f'<a href="{o["fact_source_url"]}" rel="nofollow noopener" target="_blank">'
                        f'checked 8 Dec 2026</a></td></tr>')
        ref_table = "<table><tbody>" + "".join(rows) + "</tbody></table>"

        unver = ""
        if not confirmed:
            unver = ('<div class="g-note">We do not restate '
                     f'{nm}&rsquo;s founding history here. Its official site did not serve us a '
                     'page we could verify against, and we would rather publish nothing than '
                     'publish something we have not checked. '
                     f'<a href="{o["official_website"]}" rel="nofollow noopener" target="_blank">'
                     'Read it from the source.</a></div>')

        siblings = ('<div class="g-two">' + "".join(
            f'<a class="g-pill" href="/greek-apparel/collections/{x["slug"]}">'
            f'{x["name"].split(" Fraternity")[0].split(" Sorority")[0]}</a>'
            for x in ORGS if x["slug"] != o["slug"]) + "</div>")
        faq_html = "".join(
            f"<h3>{q}</h3>\n<p>{a}</p>\n" for q, a in ed["faq"])

        body = f"""
<p class="lede" style="font-size:1.1rem">{ed["lede"]}</p>

<div class="g-warn"><strong>FABRIOZA is not affiliated with, endorsed by or licensed by
{nm}</strong> &mdash; we are a garment manufacturer. The organization&rsquo;s name is used here only to
describe who our customers are. Its name, letters, crest, shield, seal and founders&rsquo;
imagery are its own protected marks, and we do not apply them to any garment or any image on
this site without written authorisation from the rights holder or its licensee.
{"" if not o["vendor_programme_url"] else f'<br><br>{short} runs its own vendor programme &mdash; <a href="{o["vendor_programme_url"]}" rel="nofollow noopener" target="_blank">start there</a> if you need licensed, decorated goods.'}</div>

<h2>What we actually do for {short} chapters</h2>
<p>We manufacture the garment. Fabric, pattern, cut, sew, finish and &mdash; where you hold the
right to it, or your licensed partner does &mdash; decoration. Our focus for these orders is
{ed["focus"]}. Minimum is 50 pieces per style and per colourway, with a sample run from 20.</p>
{cards([p for p in CATALOGUE if p["sku"] in ed["skus"]])}
<p><a href="/greek-apparel/products">See all 24 garment models &rarr;</a></p>

<h2>Organization reference</h2>
<p>Published so you can check us against the source rather than take our word for it.</p>
{ref_table}
{unver}

<div class="g-note"><strong>On colour.</strong> We do not publish hex values for any
organization&rsquo;s colours and we will not quote a garment from one. Colour is matched to a
physical swatch or a Pantone reference that you or your licensor supplies, confirmed by a lab
dip that you sign off before bulk. A colour read off a screen is not a colour we can dye to.</p></div>

{CAPS}

<h2>Questions {short} chapters ask us</h2>
{faq_html}

<h2>The other eight</h2>
<p>We manufacture for chapters of every National Pan-Hellenic Council organization, and we are
affiliated with none of them.</p>
{siblings}
{FOOT}
"""
        faq_schema = {"@type":"FAQPage","mainEntity":[
            {"@type":"Question","name":q,
             "acceptedAnswer":{"@type":"Answer","text":a}} for q, a in ed["faq"]]}
        built.append((f"greek-apparel/collections/{o['slug']}", page(
          slug=f"greek-apparel/collections/{o['slug']}",
          title=f"{short} Custom Apparel Manufacturer &mdash; Chapter Bulk Orders | FABRIOZA",
          desc=(f"Custom apparel manufacturing for {nm} chapters: {ed['focus']}. "
                f"MOQ 50 per style, sample from 20, quote in 24 hours. "
                f"FABRIOZA is not affiliated with or licensed by {short}."),
          h1=f"{short} Chapter Apparel, Made to Order",
          tag="Garment manufacturing &middot; not an affiliated or licensed vendor",
          meta_bits=["MOQ 50 per style","Sample from 20","Quote in 24 hours","Cut &amp; sew, not blanks"],
          crumb=short, noindex=False,
          cta_h=f"Quote a {short} Chapter Order",
          cta_p="Send the garment, the roster size and the date you need them in hand.",
          cta_btn="Get a Chapter Quote", body=body,
          schema={"@context":"https://schema.org","@graph":[
            {"@type":"WebPage","@id":f"https://fabrioza.com/greek-apparel/collections/{o['slug']}#webpage",
             "url":f"https://fabrioza.com/greek-apparel/collections/{o['slug']}",
             "name":f"{short} Custom Apparel Manufacturer | FABRIOZA"},
            {"@type":"Service","name":f"Custom apparel manufacturing for {short} chapters",
             "provider":{"@type":"Organization","name":"FABRIOZA","url":"https://fabrioza.com"},
             "serviceType":"Custom apparel manufacturing",
             "areaServed":{"@type":"Country","name":"United States"}},
            faq_schema]})))

    print(f"built {len(built)} pages")
    for slug, n in built: print(f"  {n:>7,} B  /{slug}")

if __name__ == "__main__":
    main()
