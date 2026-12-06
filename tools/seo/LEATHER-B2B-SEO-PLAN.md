# SEO plan - Sialkot leather moto B2B site

Written 6 Dec 2026. Companion to `B2B-SEO-PLAYBOOK.md`: the playbook is HOW to
build without the mistakes, this is WHAT to build and in what order.

Competitor research done 6 Dec 2026 via live search. Everything marked
*unverified* is a vendor self-description, not a checked fact.

---

# 0. The thing that changes everything: this category is legally PPE

**Motorcycle protective clothing is Personal Protective Equipment in the EU
and UK.** It falls under PPE Regulation (EU) 2016/425. A leather suit sold for
riding is not apparel - it is safety equipment, and the relevant standards are:

- **EN 17092** - protective garments for motorcycle riders (classes AAA/AA/A/B/C)
- **EN 1621-1** - limb impact protectors (Level 1 / Level 2)
- **EN 1621-2** - back protectors

This is the opposite of the Fabrioza situation and it must be handled the
opposite way.

On Fabrioza, certification claims were **marketing** - they were stripped
because they could not be evidenced, and the honest "we hold none" version
read stronger. On a moto PPE site, **CE marking is a legal gate, not a
marketing badge.** A B2B buyer in the EU cannot resell an uncertified suit.
Competitors lead with it: Activon Gear's site states *CE Approved, Airbag
Compatible* (unverified).

**So decide this before the domain is bought, not after the site is built:**

| position | what the site can say | what it can sell |
|---|---|---|
| Certified to EN 17092 + EN 1621 | lead with class + level on every product page | EU/UK B2B, the whole market |
| Test reports but no CE mark | "tested to", with the report | limited; most EU buyers will refuse |
| Neither | track days, club racing, non-EU, replica/fashion only | a much smaller market |

All three are viable businesses. **Only the first can target the keywords
below**, because EU buyers search by class. Picking the wrong one and writing
the site for it is a rebuild, not an edit.

**Apply the playbook's certification rule either way:** no claim goes on the
site, schema, `llms.txt`, directories, comparison tables or auto-reply email
without a certificate number on file. In this category a false CE claim is not
an embarrassment like ISO 9001 was - it is a product-safety and legal problem.

---

# 1. Competitive position

Found operating in exactly this niche from Sialkot (all unverified):

| competitor | positioning |
|---|---|
| activongear.com | OEM & private label, 1pc/2pc suits, states CE Approved |
| shanawargear.com | suits, jackets, gloves, boots; OEM + private label |
| j-eastermann.com | racing suits, all colour combinations, logo/label customisation |
| mysteriousleathers.com | two-piece racing suits, category-level pages |
| leather-sarves.com | made to order, wholesale welcome |
| bakimforge.com | opened 2024, made-to-measure, 3-4 weeks worldwide |
| silvereagleco.shop | leather + Cordura, OEM/private label |
| **mughalapparel.com** | **already a Fabrioza competitor** - does leather wear too, MOQ 50 |

Two observations worth more than the list:

**The field is crowded but undifferentiated.** Nearly every one says the same
four things: OEM, private label, custom colours, worldwide shipping. None of
the snippets surfaced published prices, published lead times by order size, or
published certification class per product.

**That is the same gap Fabrioza exploited.** Fabrioza's one genuine
differentiator is that it publishes per-unit pricing and an MOQ calculator
when nobody else does. The leather equivalent is **publishing the protection
class, the armour level, the hide weight in oz, and the price band per
product** - because a B2B buyer sourcing moto PPE has to establish exactly
those four things before they can quote their own customer, and right now they
have to email seven factories to get them.

---

# 2. Site architecture

Max three clicks from home. Do not start with 150 pages - Fabrioza's near-
duplicate problem came from spawning product pages off one template.

```
/                                   home
/products/
  /one-piece-racing-suit
  /two-piece-racing-suit
  /touring-suit
  /leather-jacket
  /gloves  /boots  /trousers
/services/
  /oem-manufacturing
  /private-label
  /made-to-measure
  /custom-design-tech-pack
/standards/                         <- the authority hub, see section 4
  /en-17092-explained
  /ce-armour-levels-en-1621
  /how-to-verify-a-ce-certificate
/pricing                            <- the differentiator
/moq-and-sampling
/about  /factory  /contact
/blog/
```

**Rule from the playbook, applied here:** each product page must carry 300+
words that could not appear on any other product page - hide weight, panel
construction, armour pockets and which protectors fit, stretch panel
placement, perforation, hump/no hump, stitch type, break-in. If you cannot
write that, it is a section of another page, not its own URL.

---

# 3. Keyword strategy

No volume data - Semrush API units are exhausted and the shared reseller
account blocks the keyword tools (403). **Get volumes before committing**;
these are intent groupings, not verified numbers.

**Tier 1 - buyer intent, build first**

```
custom motorcycle leather suit manufacturer
motorcycle racing suit manufacturer
leather motorcycle suit supplier wholesale
private label motorcycle gear manufacturer
OEM motorcycle leather suit
custom racing suit with your logo
```

**Tier 2 - specification intent, where the money is**

These are what a serious buyer actually searches, and almost nobody targets
them because answering requires real product knowledge:

```
CE level 2 motorcycle suit manufacturer
EN 17092 AAA rated leather suit supplier
1.2mm cowhide racing suit wholesale
kangaroo leather racing suit manufacturer
made to measure leather race suit bulk
```

**Tier 3 - geography**

```
motorcycle leather suit manufacturer Pakistan / Sialkot
leather racing suit manufacturer for UK / USA / Germany / Australia brands
```

One country page per real target market, each with that market's duty, import
and certification situation written out. **Do not spawn ten country pages from
a template** - that is the duplicate trap, and the EU/UK/US certification
positions genuinely differ, so there is real content to write.

**Tier 4 - the standards hub.** See next section.

---

# 4. The /standards hub is the whole off-site strategy

Fabrioza's hardest lesson: great content does not rank without links, and
links do not arrive because you deserve them.

The leather category hands you a linkable asset that clothing never did.
**"What does CE Level 2 actually mean", "AAA vs AA vs A under EN 17092", "how
to check whether a CE certificate is real"** are questions every rider forum,
club, track-day organiser and small moto brand needs answered, and the honest
answers are hard to find. Those pages earn links, citations and AI answers in
a way "custom clothing manufacturer" never will.

Write them as reference material, not sales pages. Cite the actual standard
numbers. Include a worked example. Then outreach to riding forums, track-day
organisers and club sites - audiences that genuinely want the explainer.

This is Tier 2 of the Fabrioza backlink plan done properly from day one
instead of bolted on at month six.

---

# 5. Technical setup - do these before launch

Straight from the playbook, these are the ones that cost Fabrioza months:

- [ ] **One URL shape.** `/path` only; 301 `/path/`, `/path/index.html`
- [ ] **mod_rewrite only** in `.htaccess` - never `Redirect`/`RedirectMatch`
- [ ] **One H1 per page**, logo in a `<div>`
- [ ] **sitemap.xml** - 200s only, matches canonicals, declared in robots.txt
- [ ] **robots.txt** - Sitemap line first, AI crawlers allowed explicitly
- [ ] **Organization schema** + `sameAs` on every page
- [ ] **Product schema** per product, with the protection class as a property
- [ ] **Registered company name + NTN published** (Fabrioza publishes neither)
- [ ] **GA4 ID in the Dockerfile ARG**, not only in code - Fabrioza lost every
      marketing pageview for months to exactly this, silently
- [ ] **GSC + Bing Webmaster verified on day one**, domain property, DNS TXT
- [ ] **Backlink audit of the domain before any link building** - especially if
      the domain was previously registered

---

# 6. Order of work

**Weeks 1-2 - decide and set up.** Certification position, in writing, with
numbers on file. Domain. Technical checklist above. GSC/Bing/GA4.

**Weeks 3-6 - the core 12 pages.** Home, 7 products, pricing, MOQ/sampling,
contact. Real specs per product. Published prices if at all possible.

**Weeks 7-10 - the standards hub.** Three reference pages, written properly.
This is the authority play, not filler.

**Weeks 11-14 - services + country pages.** One country page per real market,
each genuinely different.

**From week 7, continuously - off-site.** NAP block written once; directory
submissions; outreach on the standards pages. Consistency beats bursts: the
playbook's point that stop-start link building wastes the compounding.

**Month 4+ - measure.** Position tracking against the eight competitors above.
Not the "not indexed" count - that number is never zero and is not a scoreboard.

---

# 7. What NOT to do, learned on Fabrioza

- Do **not** buy links. 97% toxic cost Fabrioza a 2,156-domain disavow and
  months of suppressed rankings.
- Do **not** publish a certification without a number on file. In this
  category that is a legal exposure, not just a credibility one.
- Do **not** spawn product or country pages from a template with the name
  swapped. 66-73% shared wording is what non-indexation actually looks like.
- Do **not** chase the GSC "not indexed" number. Watch indexed vs real pages.
- Do **not** run "Validate Fix" on intentional redirects. It can never pass and
  the red status is permanent.
- Do **not** report anything from a repo file or an exit code. Verify live.
