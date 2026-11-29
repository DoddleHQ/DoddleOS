---
description: Audit an existing site end-to-end — Search Console evidence joined with a measured crawl, one prioritized action list
---

## Language & Quality Standards

**CRITICAL**: Respond in the same language the user is using. If Vietnamese, respond in Vietnamese. If Spanish, respond in Spanish.

**Standards**: Token efficiency, sacrifice grammar for concision, list unresolved questions at end.

**Skills**: Activate `seo-audit` (id `doddle.seo.seo-audit`) for the measured crawl, `seo-reporting` (id `doddle.seo.seo-reporting`) for the Search Console layer, `seo-onpage` (id `doddle.seo.seo-onpage`) for the page-level fixes, and `seo-keyword-clustering` (id `doddle.seo.seo-keyword-clustering`) for query contention.

**Toolkit**: `dseo` (pack `doddle-seo-geo-skills`) — `dseo audit <url>`, `dseo technical <url>`, `dseo cluster`, `dseo cannibalize`.
**Live data**: `doddle.tool.v1.gsc.getSearchAnalytics` (Search Console) and `doddle.tool.v1.ga4.getReport` (sessions/conversions).

## Prerequisites

- The site must be publicly crawlable (or `dseo` is run with the allow-private flag for staging).
- Search Console needs a service account with the Search Console API enabled, added as a user on the property. Without it, the performance layer reports `⚠️ NOT AVAILABLE — configure Search Console` and the audit continues with the crawl only.

## Workflow

1. **Fix the frame.** Get the site URL, the GSC property, the current window, and the comparison basis. State all four before any number. A percentage without a window and a base is not a finding.
2. **Measure the site.** Run `dseo audit <url> --json`. Keep `scores.composite`, `completeness.categories`, and `findings[]` — this is the *deterministic* half of the audit.
3. **Pull the search layer.** Call `gsc.getSearchAnalytics` for clicks, impressions, CTR and average position by query **and** by page, current window vs comparison. Call `ga4.getReport` for organic sessions and conversions on the same windows. Tag them `live` — never blend them into the deterministic score.
   **If the Search Console MCP server is not configured, ask the user for a Performance export** (Performance → Export → CSV/XLSX) and run `dseo gsc-import <file> --window "<window>" --compare <previous.csv>`; it computes the same four checks deterministically. A queries-only export has no page per query, so cannibalisation stays NOT AVAILABLE — export both dimensions rather than estimating it.
4. **Run the four standard GSC checks** and keep each one separate:
   - CTR anomalies at position ≤ 5 — a strong rank with a weak CTR is a snippet problem, not a ranking problem.
   - Striking distance — queries at position 8–20, the cheapest visible wins.
   - Cannibalisation — two or more URLs splitting one query or intent. Run `dseo cannibalize` on the query export.
   - Winners/losers — the largest movers in both directions, with the window stated.
5. **Join the two halves.** For every URL the GSC layer flags, look up what the crawl found on that same URL in `findings[]` (title length, canonical, heading structure, schema errors, indexing signals). A GSC finding with no matching crawl finding is a *content or authority* problem, not a technical one — label it that way rather than inventing a fix.
6. **Prioritise.** Rank by impact ÷ effort. Order: technical defects that block indexing → CTR/snippet fixes at position ≤ 5 → striking-distance pushes → consolidation of cannibalising URLs → authority. Each item carries the evidence class, the exact fix, the owner, and how to verify it.
7. **State the gaps.** Every unavailable source is named. If GSC is missing, the audit is crawl-only and says so in the headline.

## Output

- **Headline:** audit score + the search-side verdict (traffic direction), each with its evidence class.
- **Scorecard:** crawl categories (technical / schema / citability) and the GSC deltas — never merged into one number.
- **Findings table:** finding → evidence class → affected URLs/queries → fix → effort → verification.
- **Prioritised plan:** ordered fixes with owners.
- **Data sources:** which tools answered, and what was `NOT AVAILABLE`.
- **One next command:** the drill-down for the single biggest finding.

Expected arguments: url property window

Arguments supplied: $ARGUMENTS
