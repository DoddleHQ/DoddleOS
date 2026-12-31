# Local baseline scorecard

Use this before changing a profile or website. The goal is a reproducible starting line, not a guessed ranking.

## Evidence rules

| Class | Use for | Rule |
|---|---|---|
| `deterministic` | `dseo schema`, `dseo technical`, `dseo audit` | Quote the envelope; do not recompute its findings in prose. |
| `live` | Connected GBP, GSC, GA4, review or rank APIs | Quote the tool response and window. |
| `user-supplied` | GBP export, grid export, screenshots, client CRM/call log | Record source, date, window and export filename. |
| `advisory` | Manual SERP review, competitor interpretation | Label as judgement; do not present as measured rank. |
| `NOT AVAILABLE` | No configured tool or supplied export | State the missing source; never estimate. |

Do not copy the playbook's case-study results, survey percentages or client outcomes into a client plan as expected results. They are source claims, not DoddleOS benchmarks.

## 1. Manual SERP baseline

Run searches from a private/incognito window with the client's location and language confirmed. Do not use the agency's personal browser history.

Run at least these query shapes for the primary service:

1. `[service] near me`
2. `[service] [city]`
3. `best [service] in [city]`

Record:

| Field | Value |
|---|---|
| Query | |
| Search location / device / language | |
| Date and time | |
| Map-pack top 3 | |
| Organic top 3 | |
| Screenshot or artifact path | |
| Notes | |

The three map-pack businesses are the immediate local competitors for category, review, citation and page comparison.

## 2. Grid-scan baseline

No grid-rank tool is configured in the registry. A grid scan may be used only when the user supplies an export or a tool result is connected later.

Required metadata for every grid dataset:

- provider/tool name;
- query;
- center address or coordinates;
- radius and unit;
- grid dimensions or point count;
- device type;
- scan date;
- whether the grid is the same as the prior month.

If the export contains top-3 count, top-3 share or average rank, quote those exported values. Do not hand-count grid cells and present the result as a computed metric unless a deterministic script performs the count. If only a screenshot exists, record it as `advisory` visual evidence.

Rerun the same query, center, radius and grid monthly. Changing the grid geometry makes month-over-month comparison invalid.

## 3. GBP performance baseline

From GBP Performance or a supplied export, record the available values and their window:

- profile views / impressions;
- website clicks;
- calls;
- direction requests;
- booking clicks, if exposed;
- discovery searches / queries;
- branded searches, if exposed;
- photo views, if exposed.

GBP search queries are especially useful: they show the service and location language Google already associates with the profile. Treat missing fields as `NOT AVAILABLE`, not zero.

## 4. Review velocity baseline

For the business and the current top three map competitors:

| Business | Total reviews | Reviews in last 90 days | Star rating | Response rate / gaps | Source |
|---|---:|---:|---:|---|---|
| Client | | | | | |
| Competitor 1 | | | | | |
| Competitor 2 | | | | | |
| Competitor 3 | | | | | |

Open each profile, sort reviews by newest, and use the profile/export date as the cutoff. The 90-day count is a velocity signal; total review count is a history signal. Do not turn the playbook's illustrative monthly targets into universal quotas. Set the client's operating cadence from the competitor range, review policy and the business's real customer volume.

## 5. Citation-discovery baseline

Use quoted searches as a discovery heuristic, not as a citation count:

1. exact current business name in quotes;
2. previous business name in quotes, if renamed;
3. old phone number in quotes;
4. old address in quotes;
5. suite/unit variants where relevant.

For each result worth checking, log:

| Listing URL | Name shown | Address shown | Phone shown | Website shown | Status |
|---|---|---|---|---|---|
| | | | | | `correct` / `mismatch` / `duplicate` / `unclaimed` |

The approximate number of Google results for a quoted name is not the number of citations. It can indicate brand/listing footprint, but each citation must be opened and checked.

## 6. Mobile and conversion baseline

Open the site on a real mobile device or use a supplied mobile PageSpeed Insights export.

Check:

- tap-to-call without scrolling;
- sticky or persistent call option where appropriate;
- short form usable without zooming;
- booking/appointment entry for businesses that book;
- proof, reviews or results above the fold;
- mobile navigation and service/town links;
- page load and Core Web Vitals from PageSpeed or CrUX;
- broken links, missing alt text, missing/duplicate titles and meta descriptions via `dseo audit` or a crawl export.

Core Web Vitals and PageSpeed values are not computed by `dseo`; mark them `NOT AVAILABLE` unless the user supplies the export or a configured tool returns them.

## 7. Baseline scorecard

| Area | Metric / observation | Value | Source | Class | Window / date |
|---|---|---:|---|---|---|
| SERP | Primary map position from client location | | Manual SERP | advisory | |
| Grid | Top-3 share / coverage | | Grid export | user-supplied/live | |
| GBP | Primary category | | Live profile / user | live/user-supplied | |
| GBP | Profile views | | GBP export | user-supplied/live | |
| GBP | Calls / website clicks / directions | | GBP export | user-supplied/live | |
| Reviews | Total / 90-day reviews / rating | | Maps or review export | user-supplied/advisory | |
| Citations | Correct / mismatch / duplicate listings | | Citation log | advisory | |
| Website | Main service page mobile score | | PageSpeed export | user-supplied/live | |
| Website | Technical findings | | `dseo audit` | deterministic | |
| AI | Recorded local prompt mentions | | Prompt log | advisory | |
| Attribution | Intake source categories | | CRM/intake form | user-supplied | |

## 8. Attribution and intake

Tag the GBP website link using the client's agreed UTM taxonomy. Do not invent a one-off parameter scheme if `measurement-plan` or the client's analytics standard already exists. A GBP-specific campaign should be distinguishable from organic blue-link traffic.

Add one source question to the intake form or first-call script:

> “How did you first find us — Google Maps/GBP, regular Google results, a review site, an AI tool, a referral, social media, or something else?”

Record the source in the CRM or call log. A plain “Google” is insufficient to separate map-pack, organic, review-site and AI visibility.

Use a main business number for citations and the canonical NAP. Call-tracking/DNI numbers are useful for attribution, but a tracking number must not become the phone number published across citations unless the business intentionally uses it as its canonical number and keeps it consistent everywhere.

## 9. When rank tools disagree with calls

If a third-party rank tracker shows a sudden crash:

1. check GSC impressions/clicks and GBP actions;
2. check the call log, CRM and booking volume;
3. check whether the tracker provider reported a data/outage issue;
4. inspect the live SERP manually from the correct location;
5. only then change the website, profile or links.

If calls, bookings and GBP actions remain stable, treat the tracker as a possible data-source failure rather than proof that rankings collapsed.
