# Indexation: what the 244 "not indexed" pages actually are

Measured 6 Dec 2026 from the Search Console **Pages** export
(`Coverage-2026-12-06.zip`, data as of 30 Nov 2026), cross-checked against the
10 Nov drilldown exports and against the live site with curl.

**The headline number is misleading and nearly all of it is healthy.**
196 indexed / 244 not indexed reads like 244 broken pages. It is not.

| reason | pages | verdict |
|---|---|---|
| Page with redirect | 123 | **normal** - our own 301s, these are *supposed* to be non-indexed |
| Alternative page with proper canonical tag | 62 | **normal** - canonical doing its job |
| Blocked by robots.txt | 37 | **deliberate** - the `?from=` attribution block |
| Duplicate, Google chose different canonical | 8 | **already being fixed** - was 22 on 10 Nov |
| Crawled - currently not indexed | 8 | **real, unexplained** - needs the URL list |
| Not found (404) | 4 | **real, minor** - needs the URL list |
| Redirect error | 1 | **already fixed** - `/moq/`, see below |
| Discovered - currently not indexed | 1 | minor |
| **total** | **244** | **~222 normal or already fixed** |

So the genuine remaining work is on the order of **12 pages, not 244.**

## The `/index.html` duplicate problem - FIXED, and this is what caused most of it

The 10 Nov "Duplicate, Google chose different canonical than user" list had 22
URLs and **21 of them ended in `/index.html`**:

```
/blog/fabric-gsm-guide/index.html
/blog/private-label-clothing-manufacturer/index.html
/blog/tech-pack-clothing-guide/index.html
...
```

Every page was reachable at BOTH `/path` and `/path/index.html`, serving
identical content, so Google saw two URLs per page and picked its own canonical.
Verified live on 6 Dec: `/index.html` variants now answer **301**, so this is
already corrected. The count falling 22 -> 8 is that fix landing, and the
leftover 8 will clear as Google recrawls.

**This is also why "Page with redirect" ROSE from 97 to 123.** Those URLs moved
from the duplicate bucket into the redirect bucket. A rising "Page with
redirect" count looked like a regression and was the opposite.

## `/moq/` - the single "Redirect error" - already fixed

Last crawled 2026-07-02, so the error is five months stale. Measured 6 Dec:

```
/moq/  ->  301 (1 hop)  ->  /moq-calculator  ->  200
```

Single hop, no loop. Nothing to do.

## The 37 "Blocked by robots.txt" are deliberate

`robots.txt` carries `Disallow: /?from=` and `Disallow: /*?from=`. Every Get a
Quote button links to `/?from=<page>#contact` so the enquiry form knows which
page produced the lead - they are the homepage and say so with a canonical, but
Google was crawling 160 of them, half the crawl budget spent re-reading the
homepage.

Worth knowing about the trade-off, because it is not free: a robots-blocked URL
cannot be crawled, so **Google can never read the canonical tag on it**. Those
URLs were already in the healthy "Alternative page with proper canonical" state
before the block. The block buys crawl budget and gives up signal quality. It
is a defensible call and it is already made; do not undo it casually, but do not
record it as a pure win either.

## What this means strategically

**Indexation is not Fabrioza's problem.** 196 URLs are indexed against 155 real
pages in the sitemap - every real page is in, with room to spare. Fixing the
remaining ~12 would change essentially nothing about traffic.

The constraint is **authority** (Authority Score 7, 97% toxic backlinks,
disavowed 6 Dec 2026 22:50 UTC+5) and the **AI-search gap**. Time spent chasing
the 244 is time not spent on those.

## Still needed

Two drilldown exports, both small:

- **Crawled - currently not indexed** (8 URLs) - the only genuinely unexplained group
- **Not found (404)** (4 URLs) - likely old links worth a 301

Search Console -> Indexing -> Pages -> click the reason row -> Export.
