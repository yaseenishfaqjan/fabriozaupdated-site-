# Position Tracking config — captured before the US rebuild (6 Dec 2026)

Semrush project 32262119, campaign `32262119_5938111`.

Captured because the plan allows only **one** tracking target (1/1) and
location/device/search engine are locked after a campaign is created, so
switching to the United States required deleting and recreating the campaign.
This file is the record of what the Pakistan campaign contained.

## Target that was replaced

| field | value |
|---|---|
| location | Pakistan |
| search engine | Google |
| language | English |
| device | Desktop |
| visibility at capture | **0%** |
| average position | **100.00** (nothing ranked) |
| estimated traffic | 0 |

Nothing ranked in Pakistan, so no ranking history of value was lost.

## The 10 keywords it tracked (volumes are the Pakistan database)

| keyword | vol | KD% | verdict for a US B2B goal |
|---|---|---|---|
| pakistan clothing manufacturers | 590 | 32 | **keep** — US brands search this to find a supplier |
| sialkot factory | 480 | 23 | drop — searched from inside Pakistan |
| sportswear manufacturer | 390 | 40 | **keep** |
| sportswear manufacturer in sialkot | 390 | 21 | drop — local-intent |
| camo jacket | 320 | 14 | drop — consumer buying one jacket, not a brand ordering 500 |
| custom clothing manufacturers | 320 | 40 | **keep** — core B2B term |
| gsm fabric | 320 | 28 | drop — informational, no buying intent |
| trucker cap | 320 | 28 | drop — consumer retail |
| what is gsm in fabric | 260 | 23 | drop — informational |
| sports companies in sialkot | 170 | 13 | drop — local/job-seeker intent |

Only 3 of 10 were US-buyer terms. Changing the country alone would have kept
measuring the wrong things.

## The 9 competitors (all Pakistani peers — re-add these)

```
methodicintl.com
abdulraheemind.com
fixeninternational.com
mughalapparel.com          <- the owner's stated benchmark
rizexapparel.com
shahmeerindustry.com
fashionflairpvt.com
camouflage.pk
sialkotsamplemasters.com
```

Semrush's own suggestions under the Pakistan database were `daraz.pk`,
`instagram.com`, `youtube.com` and similar — noise from the local database,
not competitors. Expect better suggestions once the target is the US.

---

## The US campaign that replaced it (6 Dec 2026)

Live. `fabrioza.com-1` / fid `14545259` / campaign `32263625_5938765`.
Target: **United States (Google), English, Desktop** — country-wide, not a
city, because the business sells B2B across the US.

### Why this is a second project and not the old campaign retargeted

**A Position Tracking target's location is fixed at creation.** There is no
edit control on the target row — only "Move to project...", a greyed-out
"+ Add new target" and an upgrade CTA. The plan allows **1 target per
project** (`Targets (1/1)`); 10 per project needs Pro+.

So the Pakistan campaign could not be pointed at the US. And the only
deletion Semrush offers is **"Delete project"**, whose own dialog warns it
takes Site Audit, Backlink Audit and everything else with it — the original
project holds the 156-page crawl at 89% health and the Backlink Audit the
disavow file came from, so deleting it was refused. The Pakistan campaign is
therefore **left in place and ignored**; it costs nothing and its visibility
was 0% anyway.

### The trap: the dashboard "Set up" button picks a country for you

Clicking **Set up** on the project dashboard's Visibility card creates the
campaign immediately with **no location prompt** — it chose *United Kingdom*
and pulled in 36 keywords of its own. A first attempt was lost that way and
the throwaway project had to be deleted.

The real wizard is reached from the **Position Tracking tool** instead
(`semrush.com/tracking/?fid=<fid>` → the project's own "Set up" button in
the campaign list). That one has a **Targeting step with an empty Location
field** before any keywords are chosen. Use that route.

### Keywords (10, volumes/KD from the US database)

| keyword | US volume | KD |
|---|---|---|
| low moq clothing manufacturer usa | 140 | 9 |
| clothing manufacturers low moq | 50 | 4 |
| clothing manufacturers for startups | 480 | 21 |
| custom clothing manufacturer | 480 | 22 |
| custom clothing manufacturers | 1,600 | 26 |
| custom sportswear manufacturer | 590 | 21 |
| sportswear manufacturer | 720 | 24 |
| sportswear manufacturing | 320 | 13 |
| t shirt clothing manufacturers | 480 | 8 |
| pakistan clothing manufacturers | — | — |

Only 3 of the old Pakistan list's 10 were US B2B buyer terms, so changing the
country alone would still have measured the wrong things.

### Competitors: 13 of 20, added 6 Dec 2026

All nine Pakistani peers from the old campaign, `mughalapparel.com`
included, plus four genuine US-market rivals the US database surfaced and
the Pakistan database never could: `mfgmerch.com`, `fullspeed100.com`,
`argylehaus.com`, `activewearmanufacturer.com`.

Two UI traps when adding them. **Enter does not submit** — five domains
typed with newlines concatenated into one string and added nothing. And
clicking into a field that already holds text appends rather than
replaces. Set the value with the tool's own form input and click the `+`,
one domain at a time; the last add of a long run silently fails often
enough that the count is worth re-reading after each batch.

### Baseline on day one

Visibility **0%**, Estimated Traffic **0**, Average Position **100.00** for
United States (Google) Desktop. That is the honest starting line: the site
ranks nowhere in the US for these ten terms today, which is the thing being
fixed, not a measurement fault. Semrush says more data appears the day
after creation.
