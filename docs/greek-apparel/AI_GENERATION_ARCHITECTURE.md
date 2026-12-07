# AI image generation — architecture and the rules that matter

## Pipeline

```
catalogue.py (24 products)
      -> generate.py  ... 2K, paced 8s, 3 retries, budget stop, skip-if-exists
           -> dist/images/greek/<slug>-hero.png
           -> docs/greek-apparel/PRODUCT_IMAGE_MANIFEST.json
      -> build_pages.py -> dist/greek-apparel/**/index.html
```

Provider-independent by construction: `generate.py` is the only file that
imports `google.genai`. Swapping provider means rewriting one function, not the
application.

## Rule 1 — never ask the model for text

It garbles lettering, every time. Every prompt carries an explicit negative:
*no text, no letters, no numbers, no words, no logos, no emblems, no crests,
no monograms, no brand marks, no labels, no watermarks.*

Lettering is composited afterwards with PIL, from real vector artwork. That is
also the only way to get production-accurate letters, which is what a Greek
garment is entirely about.

## Rule 2 — the model does not own the brand colour

**Measured, not assumed.** First test asked for a salmon-pink hoodie with
apple-green cuffs and returned **brown** cuffs (`#76553F` against a target of
`#8DB600`). Naming the colour three ways and saying what it must *not* be
("NOT olive, NOT khaki, NOT sage") moved it to a clean green `#86C856` — right
family, still not the target.

| | body | trim |
|---|---|---|
| salmon pink | `#EDA79C` vs `#F7A8A0` — drift 11 ✅ | — |
| crimson | `#950D21` vs `#9E1B32` — drift 24 ✅ | — |
| royal purple | `#312465` vs `#4B0082` — drift 53 ⚠️ | — |
| apple green | — | `#76553F` → `#86C856` ❌ both wrong |

**Body colour lands. Contrast trim drifts badly.** On this division the colours
*are* the nine identities, so prompting cannot be the last word: masked
hue/saturation correction in PIL, then a ΔE gate before a human ever looks.

Not yet built — the published pages are all brand-neutral charcoal, which needs
no correction. It is required before any organization colourway is produced.

## Rule 3 — measurement traps already hit

- **`loading="lazy"` breaks a broken-image check.** Off-screen images are never
  `complete`, so `complete && naturalWidth===0` reports them fine. It said 1
  broken when 18 were missing. Fetch each src, or scroll first.
- **Sampling a colour from a fixed crop box hits the background.** Two "242
  drift" readings were the grey backdrop, not the garment. A number from a box
  you have not looked at is not a measurement.
- **`grep -c WRAP` across the site returned 318.** That is `flex-wrap` in CSS.
  Real count 23.

## Manifest

`PRODUCT_IMAGE_MANIFEST.json`, one record per asset: sku, slug, view, file,
path, model, resolution, bytes, **actual cost**, colourway, licensing state,
qa_status, approved, timestamp. `approved: false` on everything — automated
generation is not approval.
