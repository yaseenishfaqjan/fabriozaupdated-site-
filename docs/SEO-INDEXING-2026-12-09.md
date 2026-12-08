# Indexing status — 9 Dec 2026

Measured from the five GSC Coverage drilldown exports plus live checks of
every URL in them. **Nothing here is read from an older note; each line was
re-tested against the live site on 9 Dec 2026.**

## The headline number is misleading

| scope | indexed | not indexed |
|---|---|---|
| **All known pages** | 187 | **256** |
| **Pages in `/sitemap.xml`** | **168** | **24** |

`256` counts every URL Google has ever seen, including ones we never asked
it to index. The number that describes the website is the second row:
**168 of 192 submitted pages are indexed (87.5%)**.

## What the 256 is actually made of

**~171 of them are one link.** Every page carries a Contact link built as
`href="/?from=/<that-page>#contact"` — the homepage with the originating
page attached for lead attribution. 171 pages emit it (306 occurrences), so
Google sees 171 distinct homepage URLs. Each one correctly returns
`<link rel="canonical" href="https://fabrioza.com/" />`, so Google files it
as *Alternate page with proper canonical tag* — **a success state, not a
failure**. They cost crawl budget and inflate the count; they do not harm
rankings.

Do **not** block `?from=` in robots.txt: Google would then be unable to read
the canonical, which is strictly worse than the present state.

`?from=` is load-bearing. `api/send-email.php:77` reads `source_page` from
the POST body and falls back to `HTTP_REFERER` — and the contact form lives
on the homepage, so the referrer would always say "homepage" and the real
originating page would be lost. Removing the parameter without replacing it
destroys lead attribution. The safe replacement is to link plain `/#contact`
and carry the origin in `sessionStorage`, read by the inline guard in
`index.html`. That touches lead capture, so it is a deliberate change, not a
cleanup.

## The 38 URLs in the exports, re-tested live

### Page with redirect — 22 URLs — **CORRECT, no action**
All 22 are deliberate 301s to real pages, and **none is in the sitemap**.
"Page with redirect" means Google indexed the destination instead. Working
as intended.

| URL | 301 → |
|---|---|
| /fleece-manufacturer-uae | /custom-fleece |
| /jacket-manufacturer-australia | /custom-jackets |
| /jacket-manufacturer-canada | /custom-jackets |
| /joggers-manufacturer-germany | /custom-joggers |
| /streetwear-manufacturer-uae | /streetwear-manufacturer |
| /streetwear-manufacturer-australia | /streetwear-manufacturer |
| /streetwear-manufacturer-uk | /streetwear-manufacturer |
| /workwear-manufacturer-germany | /custom-workwear |
| /tracksuit-manufacturer-uae | /custom-tracksuits |
| /tracksuit-manufacturer-canada | /custom-tracksuits |
| /tracksuit-manufacturer-germany | /custom-tracksuits |
| /tracksuit-manufacturer-usa | /custom-tracksuits |
| /tracksuit-manufacturer-australia | /custom-tracksuits |
| /tracksuit-manufacturer-uk | /custom-tracksuits |
| /t-shirt-manufacturer-canada | /custom-t-shirts |
| /t-shirt-manufacturer-germany | /custom-t-shirts |
| /hoodie-manufacturer-canada | /custom-hoodie-manufacturer |
| /hoodie-manufacturer-germany | /custom-hoodie-manufacturer |
| /hoodie-manufacturer-uae | /custom-hoodie-manufacturer |
| /winter-outerwear-manufacturer-germany | /custom-outerwear |
| /winter-outerwear-manufacturer-canada | /custom-outerwear |
| /winter-outerwear-manufacturer-australia | /custom-outerwear |

### Not found (404) — 4 URLs — **3 already fixed, 1 not ours**
| URL | GSC last crawled | live today |
|---|---|---|
| /streetwear/ | 2026-07-13 | **301 → /streetwear-manufacturer** |
| /sportswear/ | 2026-07-13 | **301 → /sportswear-catalog** |
| /> (malformed link) | 2026-10-24 | no longer emitted anywhere in `dist/` |
| /cdn-cgi/l/email-protection | 2026-11-28 | Cloudflare's own endpoint, not ours |

### Redirect error — 1 URL — **already fixed**
`/moq/` — last crawled 2026-07-02; today it 301s cleanly to `/moq-calculator`.

### Crawled, currently not indexed — 9 URLs — **stale, all now 301**
`/?s={search_term_string}` (a schema template literal, already
`Disallow: /?s=` in robots.txt), `/moq/index.html`,
`/custom-sportswear-manufacturer/`,
`/blog/sustainable-fashion-manufacturing-guide`, and five
`/blog/<slug>/index.html` variants. Every one was last crawled in **July
2026** and now 301s to its canonical URL.

### Duplicate, Google chose different canonical — 7 URLs
`/workwear-manufacturer-usa` (301 → /custom-workwear),
`/blog/custom-sportswear-manufacturer` (301 → /custom-sportswear-manufacturer),
and five `/blog/<slug>/index.html` variants. Consolidation working.

### Not exported
Three of the eight reasons were not included in the five zips, accounting
for roughly 218 URLs. On the evidence above these are overwhelmingly the
`?from=` homepage variants plus trailing-slash / `index.html` duplicates.
Export the remaining three reasons to confirm.

## The one thing that actually needs action: the Greek pages

Google's sitemap report says **Last read 04/12/2026, 156 discovered pages.**
`dist/sitemap.xml` holds **169**. The difference is exactly **13 — the whole
Greek section**, which shipped after 4 Dec.

**So Google has never seen the Greek pages in the sitemap.** They are not
missing, broken or penalised; they have not been submitted yet.

Everything else about them is already correct, verified live 9 Dec:
- all 13 return **200**
- all carry `<meta name="robots" content="index, follow">`
- **"GREEK LIFE" is a real `<a href="/greek-apparel">` in the header of every
  page** — checked specifically, because the homepage footer links turned out
  to be dead `<button>`s (fixed in `cdacb97`)
- the 9 organization pages are linked from the hub and from 8 product pages

### The 13 URLs
```
https://fabrioza.com/greek-apparel
https://fabrioza.com/greek-apparel/products
https://fabrioza.com/greek-apparel/wholesale-manufacturing
https://fabrioza.com/greek-apparel/chapter-bulk-orders
https://fabrioza.com/greek-apparel/collections/alpha-phi-alpha
https://fabrioza.com/greek-apparel/collections/alpha-kappa-alpha
https://fabrioza.com/greek-apparel/collections/kappa-alpha-psi
https://fabrioza.com/greek-apparel/collections/omega-psi-phi
https://fabrioza.com/greek-apparel/collections/delta-sigma-theta
https://fabrioza.com/greek-apparel/collections/phi-beta-sigma
https://fabrioza.com/greek-apparel/collections/zeta-phi-beta
https://fabrioza.com/greek-apparel/collections/sigma-gamma-rho
https://fabrioza.com/greek-apparel/collections/iota-phi-theta
```

### What to do, in order
1. **Search Console → Sitemaps → `/sitemap.xml` → ⋮ → Resubmit.** One click.
   This is what makes Google re-read it and discover all 13. Google retired
   the sitemap ping endpoint in 2023, so there is no command-line equivalent.
2. **URL Inspection → paste each of the 13 → Request Indexing.** Faster than
   waiting for the crawl. There is a daily quota of roughly 10–12, so the hub
   plus the nine organization pages in one day covers the important ones.

## Nothing has been written to Search Console

No sitemap submitted, no indexing requested, no property data changed — by
me or by any script. I have **read-only** access to nothing at all right now:
the API credential authenticates but the property has not been shared with
it. See the access note below.

## Pre-flight on the 13 Greek pages (9 Dec, measured live)

All sound: HTTP 200, `index, follow`, unique `<title>` naming each
organization, correct self-referencing canonical, 671–1091 words each.
Nothing thin, nothing blocked.

**The one caveat — the nine organization pages are similar to each other.**
Measured with `difflib.SequenceMatcher.ratio` on the rendered text:
**74–87% similar** pairwise. At sentence level, 20 identical sentences
appear on every page and each carries 14–18 of its own, so each page is
**41–47% unique**.

Note for whoever re-runs this: `quick_ratio()` reported 97–99% and is
WRONG for this purpose — it compares character multisets and ignores word
order, so near-identical vocabulary scores ~99% however the text is
arranged. Use `ratio()`, and back it with a sentence-level count.

41–47% unique is borderline. It clears outright duplication, but it is the
doorway-page shape, and Google may still fold some of the nine into one.
If a few come back as *Duplicate, Google chose different canonical*, that
is this, and the fix is more organization-specific substance — not a
technical change. The per-org editorial in `tools/greek/org_editorial.py`
(focus, SKU set, lede, FAQ) is what currently carries the difference;
widening it is what would move the number.

## Access decision, 9 Dec 2026

The owner chose **not** to grant API access. No service account on the
Search Console property, no automated submission. Sitemap resubmission and
Request Indexing are done by hand in the dashboard.

That costs less than it sounds: **"Request Indexing" cannot be automated by
anyone.** Google's Indexing API only accepts `JobPosting` and
`BroadcastEvent` pages — ordinary pages are not supported, so there is no
API behind that button. Sitemap resubmission is the only part an API could
have done.

Unused credential left on disk at
`C:\Users\PCL\.claude\secrets\fabrioza-gsc-service-account.json`
(service account `fabrioza-engine@storehouse360.iam.gserviceaccount.com`,
no access to any Search Console property). Delete it if the decision stands.
