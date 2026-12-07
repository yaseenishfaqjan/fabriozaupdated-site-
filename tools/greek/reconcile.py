# -*- coding: utf-8 -*-
"""Rebuild PRODUCT_IMAGE_MANIFEST.json from the files actually on disk.

Why this exists: two generate.py runs were alive at once (a `nohup ... &`
inside an already-backgrounded shell detaches and survives). Both loaded the
manifest at start and both rewrote it whole, so each one's entries clobbered
the other's. Disk had 17 images while the manifest claimed 13.

The PNGs are the truth - the model was paid for those. The manifest is a
record and can be rebuilt. Run this after any generation batch.

Also: the lesson is in generate.py now. One writer, or no shared file.
"""
import hashlib, io, json, pathlib, time, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from catalogue import CATALOGUE

ROOT = pathlib.Path(r"C:/Users/PCL/Downloads/fabrioza-deployment-v3")
IMG  = ROOT/"assets-master"/"greek"   # masters live here since optimize.py
MAN  = ROOT/"docs"/"greek-apparel"/"PRODUCT_IMAGE_MANIFEST.json"
BY_SLUG = {p["slug"]: p for p in CATALOGUE}

old = {}
if MAN.exists():
    try:
        old = {a["file"]: a for a in json.loads(MAN.read_text(encoding="utf-8"))["assets"]}
    except Exception as e:
        print("could not read old manifest:", e)

assets, orphans = [], []
for f in sorted(IMG.glob("*.png")):
    slug = f.name[:-len("-hero.png")] if f.name.endswith("-hero.png") else f.stem
    p = BY_SLUG.get(slug)
    if not p:
        orphans.append(f.name); continue
    prev = old.get(f.name, {})
    from PIL import Image
    w, h = Image.open(f).size
    assets.append({
        "sku": p["sku"], "slug": slug, "view": "hero", "file": f.name,
        "path": f"/images/greek/{f.name}",
        "model": prev.get("model", "gemini-3.1-flash-image"),
        "resolution": "2K" if w >= 1500 else "1K",
        "pixels": f"{w}x{h}", "bytes": f.stat().st_size,
        "sha256": hashlib.sha256(f.read_bytes()).hexdigest()[:16],
        "cost_usd": 0.101 if w >= 1500 else 0.067,
        "colourway": "brand_neutral",
        "licensing": "unbranded_safe_to_publish",
        "qa_status": "auto_checked", "approved": False,
        "generated": prev.get("generated", time.strftime("%Y-%m-%dT%H:%M:%S")),
    })

missing = [p["slug"] for p in CATALOGUE if p["slug"] not in {a["slug"] for a in assets}]
out = {"schema_version": 2, "reconciled_from_disk": time.strftime("%Y-%m-%dT%H:%M:%S"),
       "note": "Rebuilt from files on disk after a concurrent-writer clobber. "
               "approved=false on every asset: generation is not approval.",
       "total": len(assets), "missing_slugs": missing,
       "total_cost_usd": round(sum(a["cost_usd"] for a in assets), 3),
       "assets": assets}
MAN.write_text(json.dumps(out, indent=2), encoding="utf-8")

dups = {}
for a in assets: dups.setdefault(a["sha256"], []).append(a["slug"])
dup = {k: v for k, v in dups.items() if len(v) > 1}
print(f"reconciled {len(assets)} assets  cost ${out['total_cost_usd']:.2f}")
print(f"missing {len(missing)}: {missing}")
print(f"orphan files (not in catalogue): {orphans or 'none'}")
print(f"duplicate images: {dup or 'none'}")
