# -*- coding: utf-8 -*-
"""Pre-deploy gate for the Greek division. Fails loudly; prints evidence.

Checks the things that would actually embarrass us, not a checklist:
  * every product card points at an image that EXISTS (the lazy-load trap
    means the browser will not tell you this)
  * no duplicate images (same bytes = the model returned the same garment twice)
  * images are the resolution we paid for
  * the nine org pages are public, in the sitemap and linked (not orphans)
  * PUBLIC IS NOT LICENSED: no page claims FABRIOZA is a licensed, official
    or approved vendor; no Greek letter marks; no colour hex; and the
    non-affiliation notice is on every one of the nine
"""
import hashlib, io, json, pathlib, re, sys

# A Greek letter in a failure message crashes a cp1252 console, so the build
# fails with an unreadable message instead of the finding. Force UTF-8 out.
try: sys.stdout.reconfigure(encoding='utf-8', errors='backslashreplace')
except Exception: pass

ROOT = pathlib.Path(r"C:/Users/PCL/Downloads/fabrioza-deployment-v3")
DIST, DOCS = ROOT/"dist", ROOT/"docs"/"greek-apparel"
PUB = ["greek-apparel","greek-apparel/products",
       "greek-apparel/wholesale-manufacturing","greek-apparel/chapter-bulk-orders"]
orgs = json.loads((DOCS/"ORGANIZATION_SOURCE_REGISTRY.json").read_text(encoding="utf-8"))["organizations"]
fail = []; warn = []; ok = []

# 1. every <img> on every greek page resolves to a real file
missing = []
for p in sorted((DIST/"greek-apparel").rglob("index.html")):
    html = p.read_text(encoding="utf-8", errors="replace")
    for src in re.findall(r'<img[^>]+src="(/images/greek/[^"]+)"', html):
        if not (DIST/src.lstrip("/")).exists():
            missing.append(f"{p.relative_to(DIST)} -> {src}")
(ok if not missing else fail).append(
    f"image refs resolve ({len(missing)} missing)" if not missing
    else f"MISSING IMAGES ({len(missing)}): " + "; ".join(missing[:6]))

# 2. duplicates + resolution
from collections import defaultdict
h = defaultdict(list); small = []
try:
    from PIL import Image
    for f in sorted((DIST/"images"/"greek").glob("*.webp")):
        h[hashlib.md5(f.read_bytes()).hexdigest()].append(f.name)
        w, ht = Image.open(f).size
        if w < 600: small.append(f"{f.name} {w}x{ht}")
except ImportError:
    warn.append("PIL unavailable - skipped resolution check")
dups = {k: v for k, v in h.items() if len(v) > 1}
(ok if not dups else fail).append("no duplicate images" if not dups
    else f"DUPLICATES: {list(dups.values())}")
(ok if not small else warn).append("all web images >=600px wide" if not small
    else f"below 2K: {small}")

# 3. the nine ARE public now - indexable, in the sitemap, and reachable
#    (owner's decision 8 Dec 2026). This check flipped; the ones below replace
#    what it used to protect.
sm = (DIST/"sitemap.xml").read_text(encoding="utf-8")
hub = (DIST/"greek-apparel"/"index.html").read_text(encoding="utf-8")
bad = []
for o in orgs:
    f = DIST/"greek-apparel"/"collections"/o["slug"]/"index.html"
    if not f.exists():
        bad.append(f"{o['slug']}: page missing"); continue
    html = f.read_text(encoding="utf-8")
    if 'content="index, follow"' not in html:      bad.append(f"{o['slug']}: not indexable")
    if f"collections/{o['slug']}<" not in sm:      bad.append(f"{o['slug']}: NOT in sitemap")
    if f'href="/greek-apparel/collections/{o["slug"]}"' not in hub:
                                                   bad.append(f"{o['slug']}: orphan, hub does not link it")
(ok if not bad else fail).append("all 9 org pages public, in sitemap, linked from hub"
    if not bad else "; ".join(bad))

# 4. PUBLIC IS NOT LICENSED. The three things that would turn a lawful
#    descriptive page into a trademark problem, checked on every Greek page.
CLAIMS = ["officially licensed","official licensed","licensed vendor","official vendor",
          "approved vendor","authorized vendor","authorised vendor","endorsed by",
          "in partnership with","official supplier","licensed by alpha","licensed by delta",
          "we are licensed","our licence with","our license with"]
LETTERS = ["ΑΦΑ","ΑΚΑ","ΚΑΨ","ΩΨΦ",
           "ΔΣΘ","ΦΒΣ","ΖΦΒ","ΣΓΡ",
           "ΙΦΘ"]
leaks = []
for f in sorted((DIST/"greek-apparel").rglob("index.html")):
    rel  = "/" + str(f.parent.relative_to(DIST)).replace("\\","/")
    html = f.read_text(encoding="utf-8")
    body = html.split("</header>",1)[-1]
    low  = body.lower()
    for c in CLAIMS:
        # "not ... licensed vendor" and "become a licensed vendor" are fine;
        # an unqualified claim about US is not.
        for i in [m for m in range(len(low)) if low.startswith(c, m)]:
            ctx = low[max(0,i-90):i]
            if any(w in ctx for w in ("not ","no ","never ","become a","how to","their own",
                                      "its own","your licensed","a licensed partner","verified",
                                      "work with a","you already hold","if you hold")):
                continue
            leaks.append(f"{rel}: licence claim '{c}'")
    for L in LETTERS:
        if L in body: leaks.append(f"{rel}: greek letter mark {L}")
    # The footer's payment-card SVGs carry legitimate hexes, so strip markup
    # that is page CHROME before looking. The ban is on publishing an
    # organization's colour as a hex, which is a number we would then be
    # held to. (This line once held a literal  - "\b" written into a
    # non-raw string is a BACKSPACE, not a word boundary, and the regex
    # silently matched nothing. Mutation testing is what found it.)
    prose = re.sub(r"(?is)<svg[^>]*>.*?</svg>|<style[^>]*>.*?</style>", " ", body)
    if re.search(r"#[0-9A-Fa-f]{6}", prose):
        leaks.append(f"{rel}: a hex colour is printed in the body: "
                     + ", ".join(sorted(set(re.findall(r"#[0-9A-Fa-f]{6}", prose)))[:4]))
(ok if not leaks else fail).append("no licence claim, no letter marks, no colour hex"
    if not leaks else "TRADEMARK RISK: " + "; ".join(sorted(set(leaks))[:8]))

# 5. every org page carries the non-affiliation notice, and the registry
#    still says we hold nothing
p5 = []
for slug in PUB:
    html = (DIST/slug/"index.html").read_text(encoding="utf-8")
    if 'content="index, follow"' not in html: p5.append(f"/{slug} not indexable")
    if f"fabrioza.com/{slug}<" not in sm:     p5.append(f"/{slug} missing from sitemap")
for o in orgs:
    html = (DIST/"greek-apparel"/"collections"/o["slug"]/"index.html").read_text(encoding="utf-8")
    if "not affiliated with, endorsed by or licensed by" not in html:
        p5.append(f"{o['slug']}: NO non-affiliation notice")
    if o["may_publish_branded"] is not False:
        p5.append(f"{o['slug']}: registry says branded publishing is allowed")
    if o["licensing_status"] != "research_only":
        p5.append(f"{o['slug']}: licensing_status changed without evidence")
    # a founding fact may only be published if the org's own site confirmed it
    if o["fact_verification"] != "confirmed_official_site" and str(o["founded_year"]) in html:
        p5.append(f"{o['slug']}: unverified founding year is on the page")
(ok if not p5 else fail).append("4 public pages + 9 org pages: notices and registry intact"
    if not p5 else "; ".join(p5))

# 6. no invented commercial claims
man = json.loads((DOCS/"PRODUCT_CATALOGUE.json").read_text(encoding="utf-8"))
badc = [p["sku"] for p in man["products"] if p["price_status"] != "quote_on_request" or p["lead_time"]]
(ok if not badc else fail).append("no invented price/lead time" if not badc else f"INVENTED: {badc}")

print("PASS:");  [print("  +", m) for m in ok]
if warn: print("WARN:"); [print("  ~", m) for m in warn]
if fail: print("FAIL:"); [print("  X", m) for m in fail]
print(f"\n{len(ok)} passed, {len(warn)} warnings, {len(fail)} failed")
sys.exit(1 if fail else 0)
