# Competitor gap list — measured 7 Dec 2026

**What this is.** Every claim below was measured by fetching the competitor's
live site on 7 Dec 2026, not recalled and not inferred. Where a signal could
not be read reliably, it says so instead of guessing.

**Who was measured.** The 13 competitors already vetted in
`tools/semrush/position-tracking-config-2026-12-06.md`: the nine Pakistani
peers (`mughalapparel.com` is the owner's stated benchmark) plus the four
US-market rivals the US Semrush database surfaced. 11 answered `curl`;
`mfgmerch.com` and `argylehaus.com` block it and were read in a browser.

**Two measurement traps hit while doing this, recorded so the next pass does
not repeat them:**

- A regex for `ISO 9001|BSCI|OEKO-TEX|WRAP` matched **`flex-wrap`** in CSS on
  `mfgmerch.com`. "WRAP" is both a certification and a CSS value. It also
  scored Fabrioza as *having* certifications, when the hits are blog posts
  *discussing* them — see the certification section below, where the truth is
  the exact opposite.
- The same pass scored Fabrioza as lacking a price table and lead times. Both
  are false: `/pricing` carries real per-unit figures and a "Lead Time"
  column. The patterns wanted `$X per unit` and `N days lead time` phrasing.
  **A feature matrix built from one regex pass is wrong in both directions;
  every row below that matters was confirmed by reading the page.**

---

## 1. The four real gaps

Ranked by how many of the 13 competitors have the thing Fabrioza does not.

| gap | competitors with it | Fabrioza |
|---|---|---|
| **Fabric library** | 5 of 13 | none |
| **Review markup / visible reviews** | 5 of 13 | **zero, anywhere** |
| **Testimonials** | 2 of 13 | none |
| **Case studies** | 2 of 13 | none |

### 1a. Reviews — the biggest gap, and the only one nobody has won

`grep` over all 156 pages: **0** for `aggregateRating`, **0** for
`trustpilot`, **0** for `testimonial`. Someone searching "Fabrioza reviews"
finds nothing at all.

Five competitors carry review markup on-page (`mughalapparel`,
`abdulraheemind`, `shahmeerindustry`, `camouflage.pk`,
`activewearmanufacturer`). None of the 13 tracked has a Trustpilot page.

**CORRECTED 7 Dec 2026 — "an open position" overstated it.** A search for
Fabrioza's own review presence turned up a Sialkot peer outside the tracked
13, **Oita Sports Industries, with roughly 95 Trustpilot reviews at about
4.5**. `PENDING.md` already named two more with thin pages (Dravelle
Industry 3.7/1 review, Qamar Exports 3.5/1). So the bar is not "nobody has
done this" — a direct peer has won it properly, which makes this more urgent,
not less.

Those Trustpilot figures are **as reported by search results and were NOT
independently verified**: trustpilot.com answers automated requests with a
403 bot wall, and that was not worked around. Treat the numbers as
indicative; confirm in a normal browser before quoting them to anyone.

It remains the one trust signal that needs no customer consent, because the
customer publishes it, not you.

### 1b. Fabric library — the most contested gap Fabrioza lacks

`methodicintl`, `fixeninternational`, `mughalapparel`, `fashionflairpvt` and
`sialkotsamplemasters` all have one. Fabrioza has the *material* —
`/blog/fabric-gsm-guide`, `/custom-fabric-development` — but no single page a
buyer can be sent to. This is assembly, not new research.

### 1c. Testimonials and case studies — weakly contested

Only 2 of 13 each. Cheap differentiation, but both need real customers
willing to be named, which is a business decision, not a build task.

---

## 2. The scale gap — real, but it is count, not quality

| site | sitemap URLs |
|---|---|
| mughalapparel.com | **2,587** |
| sialkotsamplemasters.com | 1,052 |
| shahmeerindustry.com | 248 |
| rizexapparel.com | 196 |
| methodicintl.com | 164 |
| **fabrioza.com** | **155** |
| fashionflairpvt.com | 85 |
| camouflage.pk | 65 |
| fixeninternational.com | 53 |
| abdulraheemind.com | 12 |

**The benchmark's 2,587 is not spam.** Broken down: 27 core pages, 102
categories, **502 landing pages**, 224 blog posts. The landing pages are
`<product>-manufacturer/` and `<product>-manufacturer-<country>/` — real
buyer queries: `muay-thai-shorts-manufacturer`, `low-moq-hoodie-manufacturer`,
`boxing-shorts-manufacturer-australia`, `bjj-belt-manufacturer`.

Fabrioza runs the same pattern at **14** `*-manufacturer` pages, 45
product/service pages and 41 blog posts.

**Depth is not the problem — do not rewrite existing pages:**

| page | words |
|---|---|
| mughal `/muay-thai-shorts-manufacturer` | 3,014 |
| mughal `/low-moq-hoodie-manufacturer` | 1,302 |
| fabrioza `/custom-joggers` | 1,284 |
| fabrioza `/custom-hoodie-manufacturer` | 1,116 |

Fabrioza's pages are comparable. The gap is **how many**, not how good. See
`B2B-SEO-PLAYBOOK.md` PART 7 on the near-duplicate trap before mass-producing
them — 500 thin variants would lose more than they win.

---

## 3. Certifications — the gap the scan got backwards

The automated pass scored Fabrioza as *having* certifications. It does not.
22 pages mention a certification name; all are blog posts **discussing** the
topic. The live `/faq` says, verbatim:

> "We hold no third-party certification we can evidence today, and we will
> not list one we cannot hand you with a number you can check."

The benchmark states the opposite in homepage body copy:

> "WRAP, BSCI, Sedex SMETA, OEKO-TEX, ISO 9001, ISO 14001, GOTS and GRS
> certified"

Worth knowing before treating 11-of-13 as a stampede: on `fixeninternational`,
`methodicintl` and `camouflage.pk` the certification names appear **only in
markup, never in body copy**. Only the benchmark makes a strong, specific,
visible claim.

**Blocked on the owner, not on build work.** Nothing can be published without
issuing body + number + expiry, and `AUDIT.md` records two clients (ZYEN,
Owain) already challenging the "no certification" line. Fabrioza's current
wording is the honest position and should not be softened to match a rival.

---

## 4. What Fabrioza already leads on — and nobody is guarding

These are worth *defending and promoting*, not rebuilding.

| lead | competitors with it |
|---|---|
| **Published per-unit prices** | **0 of 13** |
| **Multi-language site** (16 pages, 6 languages) | **0 of 13** |
| Design tool | 2 of 13 |
| Order protection / escrow | 2 of 13 |
| Instant quote | 3 of 13 |

**No competitor publishes prices.** Checked `/pricing`, `/price`, `/prices`,
`/cost`, `/pricing-guide`, `/rates` on all 11 curl-reachable sites: not one
returned a page, let alone figures. Fabrioza's `/pricing` table is unique in
this set.

Head to head on the commercial terms a buyer actually compares:

| | Fabrioza | mughalapparel | rizexapparel |
|---|---|---|---|
| MOQ | **20 pcs** | 50 pcs | 50 pcs |
| Sample turnaround | **4 days** | 12–14 days | not stated |
| Order dispatch | **7 days** | not stated | not stated |
| Published prices | **yes** | no | no |

The 4-day sample against the benchmark's 12–14 is the single sharpest
number on the site and currently appears only on `/sampling-and-moq` and
`/faq`.

**GSP+ is not a gap.** The benchmark leads with "GSP+ duty-free EU access";
Fabrioza already covers it on 15 pages.

---

## 5. Recommended order

1. **Reviews.** Claim the Trustpilot profile and wire `aggregateRating`.
   Biggest gap, no competitor has won it, needs no customer consent.
2. **Promote the numbers already won.** 20-piece MOQ, 4-day sample, 7-day
   dispatch and published pricing beat the benchmark on every axis and are
   under-used outside `/pricing` and `/sampling-and-moq`.
3. **Fabric library.** Assemble from material that already exists.
4. **Landing-page expansion**, against real queries, respecting the
   near-duplicate rules in `B2B-SEO-PLAYBOOK.md` PART 7.
5. **Certifications** — owner-blocked; needs certificate numbers and the NTN.
6. **Case studies / testimonials** — needs named customers.

---

## What this does NOT measure

Traffic, rankings, domain authority, backlinks, conversion rate, real order
volume, or anything behind a competitor's quote form. It is a **feature and
content inventory of public pages on one date**. Position tracking in
`tools/semrush/` covers rankings; the 7 Dec baseline there is 0% US
visibility, which is the honest starting line.
