# Report profiles

Read during Phase 1 of `agency-reporting`. Choose exactly one primary profile per report;
an executive QBR may roll up the others. Required sections are validated by
`scripts/render_report.py` (warnings by default, errors with `--strict`).

| Profile | Required sections | Core metrics | Primary sources |
|---------|-------------------|--------------|-----------------|
| `monthly-seo` | `scoreboard`, `search-performance`, `work-completed`, `next-steps` | Clicks, impressions, CTR, avg position, organic sessions/conversions | GSC, GA4, `dseo gsc-import` |
| `technical-seo-audit` | `executive-summary`, `critical-issues`, `technical-findings`, `roadmap` | Indexability, canonicals, CWV lab/field, schema errors | `dseo audit/technical`, PageSpeed |
| `geo-ai-visibility` | `scoreboard`, `citability`, `crawler-access`, `roadmap` | Citability composite, AI-crawler access, mention/citation rates | `dseo citability/audit`, recorded prompt logs |
| `local-gbp` | `scoreboard`, `profile-completeness`, `reviews`, `next-steps` | Calls, direction requests, bookings, rating, review velocity | GBP export/insights, `seo-local` checklist |
| `paid-cro` | `scoreboard`, `paid-performance`, `cro-findings`, `experiments`, `next-steps` | Spend, CPA/CPL, ROAS, CVR, experiment deltas | Meta/Google Ads, GA4, CRO tool exports |
| `content-social` | `scoreboard`, `coverage`, `content`, `social`, `next-steps` | Coverage %, slop/citability scores, cadence, engagement | `dseo coverage`, `content-humanizer`, `dsocial` |
| `executive-qbr` | `scoreboard`, `highlights`, `risks`, `roadmap` | Cross-channel KPIs vs target, revenue/pipeline, retention signals | Rollup of the other profiles + CRM |

## Audience rules

- `executive`: scoreboard first, ≤5 primary KPIs, plain-language summary, decisions and asks.
- `practitioner`: full evidence tables, methods, per-page/query detail, reproduction commands.

## Segment rules (`regions` input)

- **Local:** one-pager — calls, bookings, rating/reviews. Owner reads in 5 minutes.
- **National:** dashboard + exec summary for sponsor, day-to-day contact, and procurement.
- **International:** per-region rollups; normalize currency explicitly; note privacy/anonymization caveats.

## Evidence rules (all profiles)

- Every number carries an evidence class and a window. Same window + dimensions for every comparison.
- Causal language must be honest: correlation ≠ causation. Label inferred causes `advisory`.
- Missing source = a gap entry (`⚠️ NOT AVAILABLE — <source> not configured`), never `0`, never omitted silently.
- Deterministic deltas/statuses are computed by `scripts/render_report.py` — never recompute in prose.
