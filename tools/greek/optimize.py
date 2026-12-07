# -*- coding: utf-8 -*-
"""Turn 2K PNG masters into web derivatives.

The masters are ~6 MB each. Nineteen of them is 109 MB. Shipping those to a
product page would be indefensible on a site whose own complaint history is
that it is slow - and putting them in git would bloat the repo permanently.

So: masters move OUT of dist/ to assets-master/greek/ (gitignored, local only),
and dist/ gets WebP derivatives at two widths:
    -card.webp   640w  - the 230px grid tile, 2x retina
    -lg.webp    1400w  - detail / zoom
PNG masters stay the source of truth for any re-crop or re-export.

OPEN ITEM: assets-master/ is local-only. It needs an off-machine home before
anyone calls these assets safe.
"""
import pathlib, shutil, sys
from PIL import Image

ROOT = pathlib.Path(r"C:/Users/PCL/Downloads/fabrioza-deployment-v3")
MAST = ROOT/"assets-master"/"greek"   # PNG masters (generate.py writes here)
WEB  = ROOT/"dist"/"images"/"greek"    # WebP derivatives (shipped)
MAST.mkdir(parents=True, exist_ok=True); WEB.mkdir(parents=True, exist_ok=True)

SIZES = [("card", 640, 80), ("lg", 1400, 82)]
moved = made = 0
before = after = 0

for png in sorted(MAST.glob("*.png")):
    before += png.stat().st_size
    im = Image.open(png).convert("RGB")
    for suffix, w, q in SIZES:
        h = round(im.height * w / im.width)
        out = WEB/f"{png.stem.replace('-hero','')}-{suffix}.webp"
        if out.exists():
            after += out.stat().st_size; continue      # already derived
        im.resize((w, h), Image.LANCZOS).save(out, "WEBP", quality=q, method=6)
        after += out.stat().st_size; made += 1
    moved += 1

print(f"masters scanned : {moved}")
print(f"webp derivatives written            : {made}")
print(f"dist image bytes {before/1e6:.1f} MB -> {after/1e6:.1f} MB "
      f"({100*after/before:.1f}%)" if before else "nothing to do")
