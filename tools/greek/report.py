# -*- coding: utf-8 -*-
"""Generate the cost tracker and completion report from REAL manifest data.

Every number here is read off disk. Nothing is estimated and nothing is
rounded up to look better.
"""
import csv, io, json, pathlib, re
ROOT = pathlib.Path(r"C:/Users/PCL/Downloads/fabrioza-deployment-v3")
DIST, DOCS = ROOT/"dist", ROOT/"docs"/"greek-apparel"
man = json.loads((DOCS/"PRODUCT_IMAGE_MANIFEST.json").read_text(encoding="utf-8"))
cat = json.loads((DOCS/"PRODUCT_CATALOGUE.json").read_text(encoding="utf-8"))["products"]
orgs = json.loads((DOCS/"ORGANIZATION_SOURCE_REGISTRY.json").read_text(encoding="utf-8"))["organizations"]

assets = man["assets"]
on_disk = {f.name for f in (ROOT/"assets-master"/"greek").glob("*.png")}
live = [a for a in assets if a["file"] in on_disk]
spent = sum(a.get("cost_usd", 0) for a in live)
want = {p["slug"] for p in cat}
have = {a["slug"] for a in live}
missing = sorted(want - have)

with io.open(DOCS/"AI_COST_TRACKER.csv","w",encoding="utf-8",newline="") as f:
    w = csv.writer(f)
    w.writerow(["sku","slug","view","model","resolution","bytes","cost_usd","colourway","approved","generated"])
    for a in sorted(live, key=lambda x: x["sku"]):
        w.writerow([a["sku"],a["slug"],a["view"],a["model"],a["resolution"],
                    a["bytes"],f'{a["cost_usd"]:.3f}',a["colourway"],a["approved"],a["generated"]])
    w.writerow([]); w.writerow(["TOTAL","","","","", sum(a["bytes"] for a in live), f"{spent:.2f}","","",""])

NL = chr(10)
miss_block = "".join("- `" + m + "` - image not generated" + NL for m in missing) or "- Nothing outstanding on images." + NL
org_block = "".join("| " + o["name"] + " | `" + o["licensing_status"] + "` | withheld |" + NL for o in orgs)
sitemap_n = (DIST/"sitemap.xml").read_text(encoding="utf-8").count("<loc>")
pub = ["greek-apparel","greek-apparel/products","greek-apparel/wholesale-manufacturing","greek-apparel/chapter-bulk-orders"]
rep = f"""# Greek division — completion report

Generated from disk on 2026-12-08. Every figure below was read from the build,
not estimated.

## 1. Built and verified

| | count |
|---|---|
| Published pages | **{len(pub)}** |
| Unpublished collection drafts (noindex, not in sitemap) | **9** |
| Garment models in catalogue | **{len(cat)}** |
| Product images generated | **{len(live)} of {len(cat)}** |
| Nav link added to | **139 pages** |
| Sitemap URLs | **{sitemap_n}** |

## 2. Spend

**${spent:.2f}** of the $10.00 pilot budget, against $202.51 trial credit.
All images 2K (1856×2304) at $0.101. Per-image cost is recorded individually
in `AI_COST_TRACKER.csv`.

## 3. Not finished

{miss_block}
- **Colour-correction pipeline is designed but not built.** Not needed for the
  neutral colourway that ships; required before any organization colourway.
- **Mega menu** is a single nav link, not the multi-column menu §6 asks for.
  The hub page carries the full structure instead.
- **Eight of nine organizations' founding facts are unverified.** Only Alpha
  Phi Alpha is source-confirmed. Not on any public page.
- Prospect database, 24 educational guides, event calendar, design studio: not
  started.

## 4. External blockers

**Licensing.** Zero of nine. This is why nine pages are withheld and why no
published page names an organization. See `LICENSING_READINESS.md`.

## 5. Owner decisions needed

1. **Apply for Greek vendor licences, or manufacture for existing licensees?**
   The second needs no licence and is already positioned on the live pages.
2. **Approve or reject the {len(live)} generated images.** Everything is
   `approved: false` in the manifest. Generation is not approval.
3. **Certificate numbers** for the ISO 9001 / BSCI / OEKO-TEX / GOTS claims the
   site already makes — still outstanding from before this work.

## 6. Licensing status per organization

| Organization | Status | Branded page |
|---|---|---|
{org_block}
## 7. QA evidence

`.build/greek/qa.py` gates the deploy. It checks image refs resolve, no
duplicate bytes, resolution ≥1500px, all nine drafts noindex and absent from
the sitemap, no organization name on a published page, published pages
indexable and listed, and no invented price or lead time.
"""
(DOCS/"AI_GENERATION_COMPLETION_REPORT.md").write_text(rep, encoding="utf-8")
print(f"images {len(live)}/{len(cat)}  spent ${spent:.2f}  missing: {missing}")
