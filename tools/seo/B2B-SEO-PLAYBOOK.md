# B2B manufacturer SEO playbook

Everything fabrioza.com learned the hard way, written so the next B2B site -
the Sialkot leather bike-suit project - does it right the first time.

Written 6 Dec 2026. Every item here is something that actually happened and
was measured, not general advice. Where a lesson cost months, it says so.

---

# PART 1 - Decide these BEFORE the first page is built

## 1.1 One URL per page. Decide the shape and enforce it.

Fabrioza served every page at BOTH `/path` and `/path/index.html`. Identical
content, two URLs. Google crawled both, picked its own canonical over ours,
and filed 21 pages under *"Duplicate, Google chose different canonical than
user"*. It took months to spot because nothing is broken - both URLs return
200 and look perfect.

Pick ONE and 301 everything else to it, on day one:

```apache
# trailing slash -> no trailing slash, and /index.html -> clean
RewriteCond %{THE_REQUEST} /index\.html[\s?] [NC]
RewriteRule ^(.*)index\.html$ /$1 [R=301,L]
RewriteCond %{REQUEST_FILENAME} !-d
RewriteRule ^(.+)/$ /$1 [R=301,L]
```

Then check all four variants of a page return the same final URL:
`/x`, `/x/`, `/x/index.html`, `/x/index.html/`.

## 1.2 Apache: mod_rewrite ONLY. Never mix in mod_alias.

`Redirect` and `RedirectMatch` (mod_alias) are silently disabled the moment
any `RewriteRule` exists in the same context. The redirect looks correct in
the file and does nothing on the server. Use `RewriteRule ... [R=301,L]` for
every single redirect, with no exceptions.

Keep redirects **single-hop**. Longest slug first in the file, or a later rule
re-catches an already-redirected URL and you get a chain.

## 1.3 Exactly one H1 per page, and the logo is NOT an H1.

Twelve Fabrioza pages had `<h1>FABRIOZA</h1>` for the logo before their real
H1. Twelve pages, identical first H1. That is one of the strongest signals
that makes Google override a canonical - and it was the likely cause of the
duplicate-canonical cluster above.

Logo is a `<div>` or `<span>`. Style it to look the same; it is not a heading.

## 1.4 The sitemap is hand-maintained unless you automate it.

Fabrioza's `sitemap.xml` is a static file. Every new page must be added by
hand or it is simply absent. Either generate it at build time or put "add to
sitemap" in the page-creation checklist. Nothing will warn you.

Rules that held up:
- list only URLs that return **200** - never a redirect source, never a 404
- one URL per page, matching the canonical exactly (same slash convention)
- declare it in `robots.txt`: `Sitemap: https://example.com/sitemap.xml`

## 1.5 Entity schema on every page, with sameAs

`Organization` schema with `sameAs` pointing at every social and directory
profile. Fabrioza has this on 138 pages and it is the one part of its
off-site foundation that was never wrong.

```json
{"@context":"https://schema.org","@type":"Organization",
 "name":"...","url":"https://...","email":"...","telephone":"...",
 "address":{"@type":"PostalAddress","addressLocality":"Sialkot",
   "postalCode":"51310","addressRegion":"Punjab","addressCountry":"PK"},
 "sameAs":["https://facebook.com/...","https://linkedin.com/company/..."]}
```

Every time a directory listing goes live, add its URL to `sameAs`. That closes
the loop - they point at you, you point back, Google reads one entity.

## 1.6 Publish the registered company name and tax number

Fabrioza publishes **no legal entity name and no NTN anywhere**. For a B2B
manufacturer asking overseas buyers to wire a 30% deposit, that is a missing
trust signal - and it also made it impossible to look the company up in the
chamber register. Put the registered name + NTN in the footer or on /contact.

---

# PART 2 - The certification rule. Read this one twice.

**Never publish a certification you cannot hand over as a number.**

Fabrioza claimed ISO 9001 across 304 mentions in 86 files. Two real clients -
ZYEN and Owain - challenged it. The claim was not documented. Everything had
to be stripped in an emergency pass, and then amfori BSCI a second time, 55
more claims across 33 files.

The cleanup was far more expensive than the claim was ever worth:

**It took three passes, because each verifier had its own blind spot.**
- Pass 1 searched strings from an opening grep - **missed 27**, including two
  on the homepage and one in `llms.txt`, the file AI assistants read.
- Pass 2 required a pronoun near the mention - missed label-style claims with
  no pronoun: `**Compliance:** amfori BSCI audited`, and a table cell
  `| Compliance | amfori BSCI audited |`.
- Pass 3 caught those plus "Verified standards: ..." on six country pages.

**After removing a claim, re-read the sentence it lived in.** Seven weeks
after the ISO sweep, the homepage FAQ in JSON-LD still read, literally:

```
"We are  for quality management, amfori BSCI audited for social standards..."
```

"We are  for quality management", double space and all - what was left when
"ISO 9001 certified" was cut out. On the homepage, in schema Google reads, for
seven weeks. **A replacement count tells you how many strings changed, never
whether what remains is English.**

**Keep generic advice, remove self-claims.** Telling a buyer "look for ISO
9001 at any factory" is true and useful. Saying "we are ISO 9001 certified" is
a claim. Fabrioza kept 60-78 generic mentions and removed every possessive
one. Scan for possession markers: `we are` / `our` / `<BRAND> is` /
`Verified standards` / `Compliance:`.

**The honest version outperformed the badge:**

> "We hold no third-party certification we can evidence today, and we will not
> list one we cannot hand you with a number you can check. Tell us what your
> buyer requires and we will say plainly whether we hold it, can obtain it, or
> cannot."

For the leather site: decide the certification position on day one, in writing,
with certificate numbers in a file. If a number does not exist, the claim does
not go on the site, the directories, the schema, `llms.txt`, the auto-reply
email, or the comparison tables. Those last four are where it hid every time.

---

# PART 3 - Backlinks: audit BEFORE you build

**Fabrioza's single biggest constraint was not content. It was links.**
Authority Score 7, 8 monthly visits, and **97% of the backlink profile toxic
from one spam network** - domains like `100ranking.com`, `178seo.com`,
`1seoservices.info`. Google discounted the whole domain. 155 well-built pages
could not outrun it.

A 2,156-domain disavow went up on 6 Dec 2026. Everything before that was
pushing a car with the handbrake on.

**For the leather site:**
1. Run a backlink audit **before** any link building, even on a brand-new
   domain. Expired/parked domains carry history.
2. Never buy links. The cleanup costs more than the links ever returned.
3. Check what a directory actually gives you before spending time on it.

**Worked example - SCCI.** Sialkot Chamber of Commerce membership sounds like
the best local link available. I opened a real member profile and the complete
field list is:

```
Contact Person · Company Name · Member Class · Member ID
Designation · Category · Address · Phone · Fax · Email · Vcard
```

**No website field. No link. Zero SEO value.** Still worth having as a trust
and entity signal, but it is not a backlink - and an afternoon would have gone
into it on the assumption that it was.

**NAP consistency is the whole game for citations.** One directory saying
"Fabrioza Apparel" and another "Fabrioza Co" splits the entity. Write the
exact block once and paste it identically everywhere.

**The asset beats the listing.** Fabrioza publishes per-unit pricing and a
working MOQ calculator - almost no manufacturer does. A directory listing
earns one link once; a tool people cite when answering "what does a 50-piece
run cost" keeps earning. For leather: published price-per-suit bands and a
made-to-measure sizing guide are the equivalents.

---

# PART 4 - Reading Search Console without being misled

## 4.1 "Not indexed" is not a bug count

Fabrioza showed **244 not indexed / 196 indexed** and it read like 244 broken
pages. The actual split:

| reason | pages | verdict |
|---|---|---|
| Page with redirect | 123 | normal - our own 301s |
| Alternative page with proper canonical | 62 | normal - canonical working |
| Blocked by robots.txt | 37 | deliberate |
| Duplicate, Google chose different canonical | 8 | real, already clearing |
| Crawled - currently not indexed | 8 | real |
| Not found (404) | 4 | real, minor |
| Redirect error | 1 | already fixed |
| Discovered - currently not indexed | 1 | minor |

**222 of 244 were healthy.** A redirected URL is *permanently* "not indexed" -
that is what a redirect means. **The number can never reach zero and chasing
it is wasted time.** Watch the *indexed* count against your real page count
instead: 196 indexed vs 155 sitemap URLs means everything is in.

## 4.2 Resubmitting the sitemap fixes nothing

Measured: **0 of 216 non-indexed URLs were in the sitemap.** They cannot be -
they are redirect sources, parameters and dead old URLs. A sitemap says "these
URLs exist"; it cannot change the status of URLs it does not contain.

## 4.3 Never run "Validate Fix" on intentional redirects

Validation on a deliberate 301 can never pass. Someone ran it on Fabrioza and
left two whole categories showing **"Validation Failed"** in red forever. That
red status was self-inflicted and was the main reason the report looked broken.

## 4.4 The data is old. Check live before you fix anything.

Every one of Fabrioza's 12 "real" problems turned out to be **already fixed**.
Report header said 30 Nov; the individual URLs were last crawled in **July**.
A one-line curl loop settled all twelve:

```bash
for u in URL1 URL2; do echo "$(curl -s -o /dev/null -w '%{http_code}' "$u")  $u"; done
```

## 4.5 A rising "Page with redirect" count can mean the fix worked

Fabrioza's went 97 -> 123 and looked like a regression. It was the
`/index.html` duplicates moving OUT of the duplicate bucket INTO the redirect
bucket. Read movements between categories, never one number alone.

---

# PART 5 - Verification traps that produced wrong answers

Each of these caused a false conclusion on Fabrioza. They are cheap to avoid
and expensive to debug.

**`grep -c` counts LINES, not occurrences.** A minified file is one line. This
produced a false "already done" on a nav change that had not shipped. Use
`grep -o ... | wc -l`.

**Grepping a built bundle for a component name proves nothing.** Names are
minified away. Search for a user-visible **string literal** instead.

**A built folder keeps orphaned chunks from earlier builds.** A grep can find
code that is never served. Resolve which chunk the page actually loads first.

**Verify live, never from the repo file.** A config in the repo may not be
what the server runs.

**Never report a deploy from its exit code.** Check timestamps and curl the
change.

**Analytics cannot be verified with curl.** Tags load `afterInteractive` and
are absent from server HTML whether they work or not. Check `typeof
window.gtag` in a browser.

**Check line endings per file before editing.** Fabrioza and Storehouse both
have mixed CRLF/LF with no rule. Writing the wrong one turns a 14-line change
into a 1,113-line diff.

```bash
python -c "import sys,pathlib;d=pathlib.Path(sys.argv[1]).read_bytes();c=d.count(bytes([13,10]));print('CRLF',c,'LF',d.count(bytes([10]))-c)" FILE
```

**Heredocs eat backslashes.** A `'\\'` inside a `<<'PY'` heredoc becomes a
syntax error. Write the script to a file and run `python -I script.py`.

---

# PART 6 - Launch checklist for the leather site

Technical
- [ ] One URL shape; all variants 301 to it
- [ ] mod_rewrite only; every redirect single-hop
- [ ] Exactly one H1 per page; logo is not an H1
- [ ] `sitemap.xml` - 200s only, matches canonicals, declared in robots.txt
- [ ] `robots.txt` - Sitemap line FIRST, AI crawlers allowed explicitly
- [ ] Self-canonical on every page
- [ ] HTTPS, www->non-www settled before launch

Content and trust
- [ ] Certification position decided, numbers on file, nothing unevidenced
- [ ] Registered company name + NTN published
- [ ] Prices published if at all possible - it is the strongest differentiator
- [ ] Every page says something only that page could say (see below)

Off-site
- [ ] Backlink audit on the domain before any link building
- [ ] Exact NAP block written once, pasted identically
- [ ] Organization schema `sameAs` updated as each profile goes live

Measurement
- [ ] GSC + Bing Webmaster verified on day one
- [ ] GA4 in the Dockerfile ARG, not just the code (Fabrioza lost **every**
      marketing pageview for months because the ARG was never declared and
      Next inlined `undefined` - nothing failed and nothing logged)
- [ ] Position tracking with real competitors

---

# PART 7 - The near-duplicate trap, for a product catalogue

This one matters most for leather, because a bike-suit catalogue is exactly
the shape that triggers it.

Fabrioza has seven product pages - t-shirts, fleece, jackets, joggers,
outerwear, tracksuits, workwear - that share **66-73% of their wording** with
each other. Same headings, same "How an order runs", same duty section, with
roughly two product-specific FAQs each.

Measure it with 7-gram shingle containment (`intersection / len(smaller)`).
Anything over about 60% between two pages is a problem.

A template is fine. A template with the product name swapped is not a page.
Each one needs material only it could carry: real leather weights in oz,
CE armour levels and the actual standard numbers, perforation options,
stitch types, hide sourcing, break-in behaviour. If you cannot write 300
words that could not appear on any other page, that page should be a section
of another page rather than its own URL.
