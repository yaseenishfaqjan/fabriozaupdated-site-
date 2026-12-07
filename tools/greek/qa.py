# -*- coding: utf-8 -*-
"""Pre-deploy gate for the Greek division. Fails loudly; prints evidence.

Checks the things that would actually embarrass us, not a checklist:
  * every product card points at an image that EXISTS (the lazy-load trap
    means the browser will not tell you this)
  * no duplicate images (same bytes = the model returned the same garment twice)
  * images are the resolution we paid for
  * NO unlicensed organization page is indexable or in the sitemap
  * no organization name leaks onto a PUBLISHED page
"""
import hashlib, io, json, pathlib, re, sys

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

# 3. the nine must be noindex AND absent from the sitemap
sm = (DIST/"sitemap.xml").read_text(encoding="utf-8")
bad = []
for o in orgs:
    f = DIST/"greek-apparel"/"collections"/o["slug"]/"index.html"
    if not f.exists():
        bad.append(f"{o['slug']}: page missing"); continue
    html = f.read_text(encoding="utf-8")
    if 'content="noindex, follow"' not in html: bad.append(f"{o['slug']}: NOT noindex")
    if f"collections/{o['slug']}" in sm:        bad.append(f"{o['slug']}: IN SITEMAP")
    if '<link rel="canonical"' in html:         bad.append(f"{o['slug']}: has canonical")
(ok if not bad else fail).append(f"all 9 drafts withheld" if not bad else "LEAK: " + "; ".join(bad))

# 4. no organization name on a PUBLISHED page
names = [o["name"].replace(" Fraternity, Inc.","").replace(" Sorority, Inc.","") for o in orgs]
leaks = []
for slug in PUB:
    html = (DIST/slug/"index.html").read_text(encoding="utf-8")
    body = html.split("</header>",1)[-1]
    for n in names:
        if n.lower() in body.lower(): leaks.append(f"/{slug}: '{n}'")
    for L in ["\u0391\u03a6\u0391","\u0394\u03a3\u0398","\u03a9\u03a8\u03a6","\u039a\u0391\u03a8"]:
        if L in body: leaks.append(f"/{slug}: greek letters {L}")
(ok if not leaks else fail).append("no org names on published pages" if not leaks
    else "TRADEMARK LEAK: " + "; ".join(leaks))

# 5. published pages ARE indexable and in the sitemap
p5 = []
for slug in PUB:
    html = (DIST/slug/"index.html").read_text(encoding="utf-8")
    if 'content="index, follow"' not in html: p5.append(f"/{slug} not indexable")
    if f"fabrioza.com/{slug}<" not in sm:     p5.append(f"/{slug} missing from sitemap")
(ok if not p5 else fail).append("4 published pages indexable + in sitemap" if not p5 else "; ".join(p5))

# 6. no invented commercial claims
man = json.loads((DOCS/"PRODUCT_CATALOGUE.json").read_text(encoding="utf-8"))
badc = [p["sku"] for p in man["products"] if p["price_status"] != "quote_on_request" or p["lead_time"]]
(ok if not badc else fail).append("no invented price/lead time" if not badc else f"INVENTED: {badc}")

print("PASS:");  [print("  +", m) for m in ok]
if warn: print("WARN:"); [print("  ~", m) for m in warn]
if fail: print("FAIL:"); [print("  X", m) for m in fail]
print(f"\n{len(ok)} passed, {len(warn)} warnings, {len(fail)} failed")
sys.exit(1 if fail else 0)
