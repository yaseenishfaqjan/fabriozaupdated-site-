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
