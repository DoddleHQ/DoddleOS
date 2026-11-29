---
description: Report SEO performance from Search Console and GA4 — deltas, winners/losers, striking distance
---

## Language & Quality Standards

**CRITICAL**: Respond in the same language the user is using. If Vietnamese, respond in Vietnamese. If Spanish, respond in Spanish.

**Standards**: Token efficiency, sacrifice grammar for concision, list unresolved questions at end.

**Skills**: Activate `seo-reporting` (id `doddle.seo.seo-reporting`) — agent `seo-strategist`.

**Toolkit**: live `gsc.getSearchAnalytics` + `ga4.getReport`; `dseo gsc-import` when the user supplies a Search Console export instead of the MCP server; `dseo cannibalize` for query contention.

## Workflow

1. **Pull** GSC for the window and its comparison basis, and GA4 for organic sessions and conversions. If the Search Console MCP server is not configured, ask the user for a Performance export (Performance → Export → CSV/XLSX) and run `dseo gsc-import <file> --window "<window>"`; use `--compare` with the previous window's export for winners/losers.
2. **Analyse** winners and losers, CTR anomalies and striking-distance queries; run `dseo cannibalize` when queries split across pages.
3. **State** every window and comparison basis next to the figure it describes.

## Output

Headline deltas · winners/losers table · striking-distance list · cannibalisation findings · next actions.

Expected arguments: property window

Arguments supplied: $ARGUMENTS
