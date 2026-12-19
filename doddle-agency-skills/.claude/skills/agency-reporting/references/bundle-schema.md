# Report bundle schema

The single input to `scripts/render_report.py`. Build this file first; never hand-write HTML.

```json
{
  "frame": {
    "client": "Acme",
    "agency": "Agency Name",
    "domain": "https://acme.example",
    "profile": "monthly-seo",
    "status": "DRAFT",
    "title": "Acme — Monthly SEO Report",
    "current_window": "2026-11-01 to 2026-11-30",
    "comparison_window": "2026-10-01 to 2026-10-31",
    "audience": "executive",
    "brand": { "name": "Agency Name", "primary": "#111827", "accent": "#2563eb" }
  },
  "metrics": [
    {
      "id": "organic_clicks",
      "label": "Organic clicks",
      "section": "search-performance",
      "target": 10000,
      "actual": 11240,
      "previous": 9800,
      "unit": "clicks",
      "class": "live",
      "source": "gsc.getSearchAnalytics",
      "window": "2026-11-01 to 2026-11-30",
      "higher_is_better": true
    }
  ],
  "sections": [
    {
      "id": "search-performance",
      "title": "Search performance",
      "summary": "One or two plain sentences. No new numbers here.",
      "findings": [
        { "severity": "high", "title": "CTR anomaly", "detail": "Evidence copied from the source envelope/export.", "evidence_class": "live" }
      ]
    }
  ],
  "recommendations": [
    { "title": "Fix striking-distance pages", "impact": "high", "effort": "medium", "kpi": "organic_clicks", "detail": "What to do, owner, and how it will be verified." }
  ],
  "gaps": [
    "⚠️ NOT AVAILABLE — GBP insights (no export supplied)"
  ]
}
```

## Field rules

| Field | Rule |
|-------|------|
| `frame.client`, `frame.profile`, `frame.current_window` | Required. Renderer exits 1 without them. |
| `frame.profile` | One of: `monthly-seo`, `technical-seo-audit`, `geo-ai-visibility`, `local-gbp`, `paid-cro`, `content-social`, `executive-qbr`. |
| `frame.status` | `DRAFT` until the blueprint approval gate passes; then `FINAL`. Draft filenames carry `DRAFT`. |
| `metrics[].actual` | Numeric, or `null` (= not measured). Never `0` for “unknown”. |
| `metrics[].class` | One of `deterministic`, `heuristic`, `live`, `third-party`, `advisory`, `not available`, `decision`. |
| `metrics[].target` | Optional. Without it the renderer marks the KPI `not_scored` instead of inventing a target. |
| `metrics[].higher_is_better` | Default `true`. Set `false` for cost/CPA-style metrics. |
| `sections[].id` | Must match the profile’s required section ids (see `profiles.md`). `--strict` fails on missing ones. |
| `findings[].severity` | `critical`, `high`, `medium`, `low`, or `info`. |
| `recommendations[]` | `title` required; `impact`, `effort`, `kpi`, `detail` recommended. |
| `brand.primary` / `brand.accent` | `#RRGGBB` hex only; anything else falls back to a neutral default. |

## Rendering

```bash
python3 scripts/render_report.py report-bundle.json --out-dir report/
python3 scripts/render_report.py report-bundle.json --previous prev-bundle.json --out-dir report/
python3 scripts/render_report.py report-bundle.json --formats html,md,csv --strict
```

Outputs: `<client>-report.html`, `<client>-report.md`, `<client>-kpis.csv`.
HTML is self-contained (inline CSS, `@media print` for PDF) and escapes all text.
