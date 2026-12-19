---
name: agency-reporting
id: doddle.agency.reporting
version: 2.0.0
blueprint: ./blueprint.yaml
description: "Produce client-ready multi-deliverable reports for SEO and digital marketing engagements — monthly SEO, technical SEO audit, GEO/AI visibility, local/GBP, paid media + CRO, content/social, and executive QBR — by normalizing evidence into one report bundle and rendering deterministic HTML, Markdown, and CSV KPI rollups. Use when asked for a client report, monthly report, audit report, QBR, KPI dashboard, or ROI proof. Do NOT use when running the underlying crawl, audit, or campaign itself (use the domain skill first), or writing net-new copy."
---

# Agency Reporting

Reports are retention instruments — they prove the retainer's worth and set up the next ask.
This skill turns evidence from many deliverables into one client-ready report: scoreboard first,
honest causal narrative second, prioritized recommendations last — rendered deterministically,
never hand-built.

**Respond in the same language the user is using.** Token efficiency: sacrifice grammar for
concision; list unresolved questions at the end.

## Deterministic Toolkit

```bash
python3 scripts/render_report.py <report-bundle.json> [--previous <prev.json>] [--strict]
python3 scripts/render_report.py <report-bundle.json> --formats html,md,csv --out-dir report/
```

The renderer validates the bundle, computes every delta/status itself, and writes
`<client>-report.html`, `<client>-report.md`, and `<client>-kpis.csv`. Read its JSON summary:
`ok`, `errors[]`, `warnings[]`, `files[]`. **STOP if `ok` is false** — fix the bundle, don't
edit around the renderer. Print the HTML to PDF from any browser (`@media print` is built in);
there is no binary PDF output.

Source evidence comes from the domain toolkit that produced it — never recompute it here:

| Evidence | Command / source |
|----------|------------------|
| SEO/GEO crawl + citability | `dseo audit <url> --json`, `dseo citability <url> --json`, `dseo html` |
| Search performance | `doddle.tool.v1.gsc.getSearchAnalytics`, or `dseo gsc-import <export> --compare <prev>` |
| Traffic/conversions | `doddle.tool.v1.ga4.getReport` |
| Pipeline/leads | `doddle.tool.v1.hubspot.contacts` |
| Coverage / content quality | `dseo coverage <inventory> <ledger>`, `content-humanizer` lint reports |
| Social evidence | `dsocial audit/report` |

## Inputs

| Input | Type | Required | Description |
|-------|------|----------|-------------|
| brief | string | yes | Engagement scope, client, KPIs/targets, reporting period |
| profile | string | no | `monthly-seo`, `technical-seo-audit`, `geo-ai-visibility`, `local-gbp`, `paid-cro`, `content-social`, `executive-qbr`; inferred and labelled when omitted — see `references/profiles.md` |
| data | string | no | Envelopes/exports to normalize (paths or pasted JSON); pull via MCP when configured, else ask |
| current_window / comparison_window | string | no | Measurement windows. Required inside every bundle; ask if missing |
| audience | string | no | `executive` (summary-first) or `practitioner` (full evidence) |
| regions | string | no | Operating scope: local \| national \| international |
| brand | object | no | `{name, primary: "#RRGGBB", accent: "#RRGGBB"}` for the HTML header |
| previous_bundle | string | no | Prior `report-bundle.json` for the auto-generated changes section |

## Outputs

| Output | Type | Description |
|--------|------|-------------|
| report_bundle | json | Normalized `report-bundle.json` — the single source everything renders from |
| kpi_summary | json | Machine-readable rollup: metric, target, actual, delta, status, class |
| recommendations | markdown | Prioritized next-period recommendations with impact, effort, KPI |
| report_html | html | Self-contained client deliverable (print to PDF for a PDF copy) |
| report_markdown | markdown | Same report as Markdown |
| kpi_rollup | csv | Flat KPI table for Looker Studio / Sheets / dashboards |

## Workflow

1. **Frame.** Confirm client, profile, audience, windows, and targets from the brief/SOW.
   STOP and ask if the window or profile is genuinely ambiguous. Read `references/profiles.md`.
2. **Gather evidence.** Pull each source above. Name every unavailable source now — it becomes
   a `gaps[]` entry later, never a silent omission.
3. **Build the bundle.** Normalize into `report-bundle.json` per `references/bundle-schema.md`.
   Every metric gets `class`, `source`, and `window`. `actual: null` means not measured.
4. **Validate + render.** Run `scripts/render_report.py`. Fix every error; read warnings aloud
   in the report. Use `--previous` whenever a prior bundle exists.
5. **Narrate — no new numbers.** Scoreboard first (renderer-computed statuses), then per-section:
   what moved, what we did, causal read labeled honestly (correlation vs causation), blocker if red.
   You may reorder emphasis and add context; you may not compute a delta or total the renderer
   did not produce.
6. **Recommendations.** 3–5 prioritized next-period items, each with impact, effort, the KPI it
   moves, and how it will be verified. End with next period's plan preview; near renewal, add
   the cumulative value summary vs investment.
7. **Approval gate.** Keep `status: DRAFT` (and `DRAFT` in filenames) until a human approves
   this specific artifact. Only then set `FINAL`, re-render, and share outside the workspace.
8. **Deliver in chat:** headline + 1–2 movers + artifact paths + exactly one next command.
   Never paste the report body into chat.

## Report rules

- **Scoreboard first.** A report that buries numbers in prose reads as spin. If targets don't
  exist, flag the gap and set them now — never invent retroactive targets.
- **Never fabricate a number.** No MCP/export/envelope value = `⚠️ NOT AVAILABLE — <source>`.
- **Same window, same dimensions** for every comparison. A percentage without a window and a
  base is not a finding.
- **Keep evidence classes separate** (`deterministic` / `heuristic` / `live` / `third-party` /
  `advisory` / `not available`). Never blend a live metric into a deterministic score.
- **Confidentiality:** customer names, emails, and addresses from platform MCPs never enter the
  bundle. Cite counts, not people.
- **Reproduce, don't edit.** To revise: fix the bundle or re-run the source command, re-render.

## Common mistakes

| Mistake | Why it's wrong | Do this instead |
|---------|----------------|-----------------|
| Hand-writing HTML/Markdown tables | Unreproducible; arithmetic drift | Render from the bundle with `render_report.py` |
| Computing deltas in prose | Invented numbers | Let the renderer compute; copy its values |
| `0` for a missing actual | Not measured ≠ zero | `null` in the bundle → “Not measured” + a gap entry |
| Activity-only reporting | Outputs ≠ value | Scoreboard vs targets, then narrative |
| Hiding red metrics | Trust collapses at the first surprise | Lead with status flags; honest causal reads |
| Sharing before approval | Unreviewed client artifact | `DRAFT` until the gate passes |

## Related skills

- `doddle.b2b.qbr` — QBR deck structure and expansion triggers (national/committee)
- `doddle.local.gbp`, `doddle.local.reviews` — local proof metrics for the `local-gbp` profile
- `seo-reporting`, `geo-report`, `gsc-reporting` — the domain evidence this skill packages
- `doddle.agency.client-onboarding` — supplies the success criteria scored against
- `doddle.agency.proposals` — the promised outcomes this must prove
- `doddle.marketing.analytics-attribution` — deeper “why” analysis behind a movement
- `doddle.marketing.measurement-plan` — KPI definitions and decision rules consumed here
