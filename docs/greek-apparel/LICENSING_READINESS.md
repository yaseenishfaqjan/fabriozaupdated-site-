# Greek licensing readiness — FABRIOZA

**Status as of 8 December 2026: FABRIOZA holds no Greek licence. Zero of nine.**

This is the document to read before anyone publishes a branded page, quotes a
chapter for lettered apparel, or tells a buyer we are a Greek vendor.

---

## Why this gates the whole division

The nine NPHC organizations' names, Greek letters, crests, shields, seals and
founders' imagery are registered trademarks, and they are actively licensed and
actively enforced. This is not a dormant right nobody polices — the
organizations run vendor programmes precisely because they pursue people who
skip them.

So the commercial risk is not "Google might not rank the page". It is a
cease-and-desist, a platform takedown, and a licensing office that remembers
the name FABRIOZA when we later apply properly.

**Consequence for the build:** every public page in this division is unbranded.
The nine collection pages exist, are complete, and ship `noindex`, absent from
the sitemap, linked from nothing.

---

## What is published vs withheld

| Page | State | Why |
|---|---|---|
| `/greek-apparel` | **published** | No marks. Describes manufacturing capability. |
| `/greek-apparel/products` | **published** | 24 blank garments, neutral colourway. |
| `/greek-apparel/wholesale-manufacturing` | **published** | Sells to licence *holders*. Needs no licence of our own. |
| `/greek-apparel/chapter-bulk-orders` | **published** | Sells manufacturing, states the licence is the customer's. |
| `/greek-apparel/collections/*` (nine) | **withheld** | Names an organization. Cannot publish without a licence. |

Enforced in code, not by memory: the nine carry `<meta name="robots"
content="noindex, follow">`, and `build_pages.py` never adds them to
`sitemap.xml`. `registry.py` sets `may_publish_branded: false` on all nine and
that is the flag any future template must read.

---

## The two colour fields, and why they are separate

This is the mistake most likely to cost real money, so it is structural rather
than a note.

- `preview_colors[].preview_hex` — **provisional**. Chosen by us to sit near the
  published colour *name*. Not supplied by the organization. Not approved by
  anyone. For website preview only.
- `approved_textile_colors` / `approved_thread_colors` — **null on all nine.**
  The real Pantone and thread references, once a licensor signs them off.

A garment is never quoted, dyed or sampled from a preview hex. Two
organizations in the registry publish "Crimson and Cream" and two publish
"Royal Blue" — the preview hexes we chose for them are *identical*, which they
almost certainly are not in reality. Treating preview as approved would ship
the wrong crimson to a sorority that knows exactly what theirs looks like.

---

## Per-organization status

All nine: `licensing_status: research_only`, `licence_evidence: null`,
`licence_expiry: null`, `authorized_territories: []`.

| Organization | Founded | Licensing reference to pursue |
|---|---|---|
| Alpha Phi Alpha | 1906, Cornell ✅verified | greeklicensing.com |
| Alpha Kappa Alpha | 1908, Howard | greeklicensing.com |
| Kappa Alpha Psi | 1911, Indiana | mediakit.kappaalphapsi1911.com |
| Omega Psi Phi | 1911, Howard | oppf.org/vendors |
| Delta Sigma Theta | 1913, Howard | greeklicensing.com |
| Phi Beta Sigma | 1914, Howard | greeklicensing.com |
| Zeta Phi Beta | 1920, Howard | greeklicensing.com |
| Sigma Gamma Rho | 1922, Butler | greeklicensing.com |
| Iota Phi Theta | 1963, Morgan State | iotaphitheta.org/become-a-vendor |

⚠️ **Only Alpha Phi Alpha's founding facts are source-verified** (Cornell,
4 Dec 1906). The other eight are recorded from general knowledge and carry
`fact_verification: pending_official_source_check`. They are not on any
published page. **Verify them against each organization's own site before they
appear anywhere public or drive a Founders' Day campaign date.**

Which licensing agency represents which organization is also **not verified** —
the URLs above are where to look, not confirmed answers.

---

## Open question the owner must answer

**Is FABRIOZA applying for vendor licences, or selling to brands that already
hold them?**

They lead to different businesses:

- **Apply for licences.** Long, per-organization, likely requires a US entity,
  insurance and royalty reporting. Overseas manufacturing under a licence may
  need separate approval — *unconfirmed, and worth asking before applying.*
- **Manufacture for existing licensees.** Needs **no licence of our own**. The
  brand holds it; we are the factory. Sellable immediately, and the three
  published pages already position for exactly this.

The build does not block on the answer. It is built so the second is live now
and the first is one flag flip away.

---

## 8 Dec 2026 — the nine organization pages went PUBLIC

Owner's instruction, given in writing: *"we have the authority to pulish this so
publish all fo these so that we can get the alltraffic"*. The nine pages are now
indexable, in the sitemap and linked from the hub.

**PUBLIC IS NOT LICENSED, and nothing in this file changed to say it is.**
`licensing_status` is still `research_only` on all nine and `may_publish_branded`
is still `False`. The owner said FABRIOZA has the authority to publish the pages.
The owner did not say FABRIOZA holds a licence from any of the nine, and no
licence document has been supplied, so no page claims one.

What the pages do, which needs no licence:

- use each organization's **name** descriptively, to say who our customers are
- carry a non-affiliation notice above the fold on every page
- link to that organization's **own** vendor programme for licensed decorated goods
- show blank garments only — no letters, crest, shield, seal or founders' imagery
- publish **no colour hex** for any organization, and quote no colour from one

What would make this unlawful, and what `qa.py` now fails the build on:

| if a page ever says / shows | gate |
|---|---|
| "officially licensed", "licensed vendor", "approved vendor", "endorsed by" about us | check 4 |
| a Greek letter mark (ΑΦΑ, ΔΣΘ, ΩΨΦ …) | check 4 |
| any `#rrggbb` in page prose | check 4 |
| a missing non-affiliation notice | check 5 |
| `licensing_status` or `may_publish_branded` edited without evidence | check 5 |
| a founding fact we did not verify at the source | check 5 |

All six verified to fail by mutation on 8 Dec 2026. One of them could not have:
the hex check held a literal `` (a `` written into a non-raw string is a
BACKSPACE, not a word boundary) and matched nothing. Mutation testing found it;
reading the file did not, because the console renders the byte invisibly.

### Founding facts were checked at the source

Eight of nine confirmed against the organization's **own** website on 8 Dec 2026.
`deltasigmatheta.org` refused the request (HTTP 403), so **Delta Sigma Theta's
founding year and institution are not published on its page** — the page says so
and links to the source instead. `fact_verification` records which is which, and
check 5 fails the build if an unverified year reaches a page.

Only two organizations state their colours in their own words on their own site
(Alpha Kappa Alpha, Sigma Gamma Rho); only those two have colours printed.

### Still open for the owner

1. **If FABRIOZA does hold licences, send the documents.** The pages can then say
   so, which is worth far more than what they say now. Zeta Phi Beta publishes a
   *verified licensed vendor list* — a claim we cannot back is checkable by any
   customer in one click.
2. **Approved colour references.** Still null for all nine. No garment may be
   quoted from a preview hex.
