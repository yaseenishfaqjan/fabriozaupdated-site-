# Greek division — completion report

Generated from disk on 2026-12-08. Every figure below was read from the build,
not estimated.

## 1. Built and verified

| | count |
|---|---|
| Published pages | **4** |
| Unpublished collection drafts (noindex, not in sitemap) | **9** |
| Garment models in catalogue | **24** |
| Product images generated | **22 of 24** |
| Nav link added to | **139 pages** |
| Sitemap URLs | **160** |

## 2. Spend

**$2.22** of the $10.00 pilot budget, against $202.51 trial credit.
All images 2K (1856×2304) at $0.101. Per-image cost is recorded individually
in `AI_COST_TRACKER.csv`.

## 3. Not finished

- `duffel-bag` - image not generated
- `snapback-cap` - image not generated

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
2. **Approve or reject the 22 generated images.** Everything is
   `approved: false` in the manifest. Generation is not approval.
3. **Certificate numbers** for the ISO 9001 / BSCI / OEKO-TEX / GOTS claims the
   site already makes — still outstanding from before this work.

## 6. Licensing status per organization

| Organization | Status | Branded page |
|---|---|---|
| Alpha Phi Alpha Fraternity, Inc. | `research_only` | withheld |
| Alpha Kappa Alpha Sorority, Inc. | `research_only` | withheld |
| Kappa Alpha Psi Fraternity, Inc. | `research_only` | withheld |
| Omega Psi Phi Fraternity, Inc. | `research_only` | withheld |
| Delta Sigma Theta Sorority, Inc. | `research_only` | withheld |
| Phi Beta Sigma Fraternity, Inc. | `research_only` | withheld |
| Zeta Phi Beta Sorority, Inc. | `research_only` | withheld |
| Sigma Gamma Rho Sorority, Inc. | `research_only` | withheld |
| Iota Phi Theta Fraternity, Inc. | `research_only` | withheld |

## 7. QA evidence

`.build/greek/qa.py` gates the deploy. It checks image refs resolve, no
duplicate bytes, resolution ≥1500px, all nine drafts noindex and absent from
the sitemap, no organization name on a published page, published pages
indexable and listed, and no invented price or lead time.
