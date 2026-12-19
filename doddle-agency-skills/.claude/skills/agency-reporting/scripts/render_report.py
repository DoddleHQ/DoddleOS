#!/usr/bin/env python3
"""render_report.py — deterministic renderer for agency-reporting bundles.

Reads one normalized ``report-bundle.json`` and renders client deliverables:

* self-contained HTML (inline CSS, print-to-PDF friendly, no external assets)
* Markdown
* CSV KPI rollup (for Looker Studio / Sheets)

Stdlib only. The renderer computes deltas/statuses itself so the model never
does arithmetic in prose. A metric with ``actual: null`` renders as
"Not measured" — never as 0.

Usage:
  python3 scripts/render_report.py report-bundle.json
  python3 scripts/render_report.py report-bundle.json --out-dir report/
  python3 scripts/render_report.py report-bundle.json --previous prev.json --strict

Prints a JSON summary (ok / errors / warnings / files) to stdout.
Exit code is 1 when validation errors exist, or when --strict and warnings exist.
"""

from __future__ import annotations

import argparse
import csv
import html
import io
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

RENDERER_VERSION = "1.0.0"

PROFILES: Dict[str, Dict[str, Any]] = {
    "monthly-seo": {
        "title": "Monthly SEO Report",
        "required_sections": ["scoreboard", "search-performance", "work-completed", "next-steps"],
    },
    "technical-seo-audit": {
        "title": "Technical SEO Audit",
        "required_sections": ["executive-summary", "critical-issues", "technical-findings", "roadmap"],
    },
    "geo-ai-visibility": {
        "title": "GEO / AI Visibility Report",
        "required_sections": ["scoreboard", "citability", "crawler-access", "roadmap"],
    },
    "local-gbp": {
        "title": "Local SEO & Google Business Profile Report",
        "required_sections": ["scoreboard", "profile-completeness", "reviews", "next-steps"],
    },
    "paid-cro": {
        "title": "Paid Media & CRO Report",
        "required_sections": ["scoreboard", "paid-performance", "cro-findings", "experiments", "next-steps"],
    },
    "content-social": {
        "title": "Content & Social Report",
        "required_sections": ["scoreboard", "coverage", "content", "social", "next-steps"],
    },
    "executive-qbr": {
        "title": "Executive QBR Report",
        "required_sections": ["scoreboard", "highlights", "risks", "roadmap"],
    },
}

EVIDENCE_CLASSES = {
    "deterministic", "heuristic", "live", "third-party", "advisory", "not available", "decision",
}
SEVERITIES = {"critical", "high", "medium", "low", "info"}
STATUSES = {"on_track", "at_risk", "off_track", "not_scored", "not_available"}
HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


def _norm_id(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", str(text).strip().lower()).strip("-")


def _is_number(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _fmt(value: Any) -> str:
    if value is None:
        return "Not measured"
    if isinstance(value, float):
        text = f"{value:,.2f}"
        return text.rstrip("0").rstrip(".") if "." in text else text
    return str(value)


def _metric_status(metric: Dict[str, Any]) -> Tuple[Optional[float], str]:
    target = metric.get("target")
    actual = metric.get("actual")
    if actual is None:
        return None, "not_available"
    if target is None or not _is_number(target) or float(target) == 0:
        return None, "not_scored"
    delta_pct = round(((float(actual) - float(target)) / abs(float(target))) * 100, 2)
    higher = metric.get("higher_is_better", True) is not False
    if higher:
        meets = float(actual) >= float(target)
        shortfall = (float(target) - float(actual)) / abs(float(target))
    else:
        meets = float(actual) <= float(target)
        shortfall = (float(actual) - float(target)) / abs(float(target))
    if meets:
        status = "on_track"
    elif shortfall <= 0.10:
        status = "at_risk"
    else:
        status = "off_track"
    supplied = str(metric.get("status") or "")
    return delta_pct, supplied if supplied in STATUSES else status


def validate_bundle(bundle: Dict[str, Any], strict: bool = False) -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []
    frame = bundle.get("frame") or {}
    profile = frame.get("profile")
    if not frame.get("client"):
        errors.append("frame.client is required")
    if not profile:
        errors.append("frame.profile is required")
    elif profile not in PROFILES:
        errors.append(f"unknown profile '{profile}' (expected one of: {', '.join(sorted(PROFILES))})")
    if not frame.get("current_window"):
        errors.append("frame.current_window is required (a percentage without a window is not a finding)")

    metrics = bundle.get("metrics") or []
    if not metrics:
        warnings.append("bundle has no metrics — the scoreboard will be empty")
    for i, metric in enumerate(metrics):
        if not isinstance(metric, dict) or not metric.get("label"):
            errors.append(f"metrics[{i}] is missing a label")
            continue
        cls = str(metric.get("class") or "advisory").lower()
        if cls not in EVIDENCE_CLASSES:
            errors.append(f"metric '{metric.get('label')}' has unknown evidence class '{cls}'")
        if metric.get("actual") is not None and not _is_number(metric.get("actual")):
            errors.append(f"metric '{metric.get('label')}' actual must be numeric or null")

    section_ids = {_norm_id(str(s.get("id") or s.get("title") or "")) for s in (bundle.get("sections") or []) if isinstance(s, dict)}
    if profile in PROFILES:
        for req in PROFILES[profile]["required_sections"]:
            if req not in section_ids:
                msg = f"profile '{profile}' is missing section '{req}'"
                (errors if strict else warnings).append(msg)

    for s in bundle.get("sections") or []:
        if not isinstance(s, dict):
            errors.append("each section must be an object")
            continue
        for finding in s.get("findings") or []:
            sev = str((finding or {}).get("severity") or "medium").lower()
            if sev not in SEVERITIES:
                errors.append(f"finding severity '{sev}' is not one of {sorted(SEVERITIES)}")
    for r in bundle.get("recommendations") or []:
        if isinstance(r, dict) and not r.get("title"):
            errors.append("each recommendation needs a title")
    return errors, warnings


def _enrich(bundle: Dict[str, Any]) -> Dict[str, Any]:
    out = dict(bundle)
    metrics = []
    for metric in bundle.get("metrics") or []:
        m = dict(metric)
        delta_pct, status = _metric_status(m)
        m["delta_pct"] = delta_pct
        m["status"] = status
        m["class"] = str(m.get("class") or "advisory").lower()
        metrics.append(m)
    out["metrics"] = metrics
    return out


def _previous_index(previous: Optional[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    idx: Dict[str, Dict[str, Any]] = {}
    if not previous:
        return idx
    for m in previous.get("metrics") or []:
        key = str(m.get("id") or m.get("label") or "")
        if key:
            idx[key] = m
            idx[key.lower()] = m
    return idx


def _diff_rows(bundle: Dict[str, Any], previous: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
    idx = _previous_index(previous)
    rows: List[Dict[str, Any]] = []
    for m in bundle.get("metrics") or []:
        key = str(m.get("id") or m.get("label") or "")
        prev = idx.get(key) or idx.get(key.lower())
        if not prev or not _is_number(m.get("actual")) or not _is_number(prev.get("actual")):
            continue
        delta = round(float(m["actual"]) - float(prev["actual"]), 2)
        pct = round(delta / abs(float(prev["actual"])) * 100, 2) if float(prev["actual"]) else None
        rows.append({"label": m.get("label"), "previous": prev.get("actual"),
                     "actual": m.get("actual"), "delta": delta, "delta_pct": pct})
    return rows


def _frame(bundle: Dict[str, Any]) -> Dict[str, Any]:
    frame = dict(bundle.get("frame") or {})
    brand = dict(frame.get("brand") or {})
    primary = brand.get("primary") if HEX_RE.match(str(brand.get("primary") or "")) else "#111827"
    accent = brand.get("accent") if HEX_RE.match(str(brand.get("accent") or "")) else "#2563eb"
    frame["brand"] = {"primary": primary, "accent": accent, "name": brand.get("name") or frame.get("agency") or ""}
    profile = frame.get("profile")
    frame["profile_title"] = (PROFILES.get(profile, {}) or {}).get("title", profile or "Report")
    frame.setdefault("status", "DRAFT")
    return frame


def render_markdown(bundle: Dict[str, Any], previous: Optional[Dict[str, Any]] = None) -> str:
    b = _enrich(bundle)
    f = _frame(b)
    lines: List[str] = []
    lines.append(f"# {f.get('title') or f['profile_title']} — {f.get('client', '')}")
    lines.append("")
    lines.append(f"**Profile:** {f['profile_title']} (`{f.get('profile')}`) · "
                 f"**Status:** {f.get('status')} · **Window:** {f.get('current_window')}"
                 + (f" vs {f.get('comparison_window')}" if f.get("comparison_window") else ""))
    if f.get("domain"):
        lines.append(f"**Property:** {f['domain']}")
    if f.get("audience"):
        lines.append(f"**Audience:** {f['audience']}")
    lines.append("")

    lines.append("## Scoreboard")
    lines.append("")
    if b["metrics"]:
        lines.append("| KPI | Target | Actual | Delta vs target | Status | Class |")
        lines.append("|---|---:|---:|---:|---|---|")
        for m in b["metrics"]:
            delta = "—" if m["delta_pct"] is None else f"{m['delta_pct']:+.1f}%"
            lines.append(f"| {m.get('label')} | {_fmt(m.get('target'))} | {_fmt(m.get('actual'))} | {delta} | {m['status']} | {m['class']} |")
    else:
        lines.append("_No metrics supplied._")
    lines.append("")

    diffs = _diff_rows(b, previous)
    if diffs:
        lines.append("## Changes since previous report")
        lines.append("")
        lines.append("| Metric | Previous | Current | Change |")
        lines.append("|---|---:|---:|---:|")
        for d in diffs:
            pct = "" if d["delta_pct"] is None else f" ({d['delta_pct']:+.1f}%)"
            lines.append(f"| {d['label']} | {_fmt(d['previous'])} | {_fmt(d['actual'])} | {_fmt(d['delta'])}{pct} |")
        lines.append("")

    for section in b.get("sections") or []:
        if _norm_id(str(section.get("id") or "")) == "scoreboard":
            continue  # rendered above as the KPI table
        title = section.get("title") or _norm_id(str(section.get("id") or "Section")).replace("-", " ").title()
        lines.append(f"## {title}")
        lines.append("")
        if section.get("summary"):
            lines.append(str(section["summary"]))
            lines.append("")
        for finding in section.get("findings") or []:
            sev = str(finding.get("severity") or "medium").upper()
            lines.append(f"- **[{sev}] {finding.get('title', 'Finding')}** — {finding.get('detail', '')}")
        if section.get("findings"):
            lines.append("")

    recs = b.get("recommendations") or []
    if recs:
        lines.append("## Recommendations")
        lines.append("")
        for i, r in enumerate(recs, start=1):
            bits = [f"{i}. **{r.get('title')}**"]
            if r.get("impact"):
                bits.append(f"Impact: {r['impact']}.")
            if r.get("effort"):
                bits.append(f"Effort: {r['effort']}.")
            if r.get("kpi"):
                bits.append(f"Moves: {r['kpi']}.")
            if r.get("detail"):
                bits.append(str(r["detail"]))
            lines.append(" ".join(bits))
        lines.append("")

    gaps = b.get("gaps") or []
    if gaps:
        lines.append("## Not measured / gaps")
        lines.append("")
        for g in gaps:
            lines.append(f"- {g}")
        lines.append("")

    lines.append("---")
    lines.append(f"_Rendered by agency-reporting renderer v{RENDERER_VERSION}. "
                 f"`null` / blank actuals mean **not measured**, never zero. "
                 f"Every delta above is computed by the renderer from the bundle — re-run the "
                 f"source commands to reproduce._")
    lines.append("")
    return "\n".join(lines)


def _css(primary: str, accent: str) -> str:
    return f"""
:root{{--primary:{primary};--accent:{accent}}}
*{{box-sizing:border-box}}body{{font-family:-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;color:#111827;margin:0;line-height:1.55}}
header.hero{{background:var(--primary);color:#fff;padding:2.2rem 1.5rem}}
header.hero h1{{margin:.2rem 0;font-size:1.9rem}}header.hero .meta{{opacity:.85;font-size:.95rem}}
main{{max-width:980px;margin:0 auto;padding:1.5rem}}h2{{border-bottom:3px solid var(--accent);padding-bottom:.3rem;margin-top:2.2rem}}
table{{border-collapse:collapse;width:100%;margin:.8rem 0}}th,td{{border:1px solid #e5e7eb;padding:.5rem .6rem;text-align:left;vertical-align:top}}
th{{background:#f3f4f6}}td.num,th.num{{text-align:right}}
.pill{{display:inline-block;padding:.1rem .5rem;border-radius:999px;font-size:.78rem;font-weight:600}}
.on_track{{background:#dcfce7;color:#166534}}.at_risk{{background:#fef9c3;color:#854d0e}}.off_track{{background:#fee2e2;color:#991b1b}}
.not_scored,.not_available{{background:#e5e7eb;color:#374151}}
.callout{{border:1px solid #f59e0b;background:#fffbeb;border-radius:8px;padding:1rem}}
footer{{max-width:980px;margin:0 auto;padding:1rem 1.5rem 2.5rem;color:#6b7280;font-size:.85rem}}
@media print{{header.hero{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}main{{max-width:none}}a{{color:inherit;text-decoration:none}}}}
""".strip()


def render_html(bundle: Dict[str, Any], previous: Optional[Dict[str, Any]] = None) -> str:
    b = _enrich(bundle)
    f = _frame(b)
    brand = f["brand"]
    esc = html.escape

    def cell(v: Any, num: bool = False) -> str:
        cls = ' class="num"' if num else ""
        return f"<td{cls}>{esc(_fmt(v))}</td>"

    rows: List[str] = []
    for m in b["metrics"]:
        delta = "—" if m["delta_pct"] is None else f"{m['delta_pct']:+.1f}%"
        rows.append(
            "<tr>" + cell(m.get("label")) + cell(m.get("target"), True) + cell(m.get("actual"), True)
            + f"<td class='num'>{esc(delta)}</td>"
            + "<td><span class='pill " + esc(m['status']) + "'>" + esc(m['status'].replace('_', ' ')) + "</span></td>"
            + cell(m["class"]) + "</tr>"
        )
    tbody = "".join(rows) if rows else "<tr><td colspan='6'>No metrics supplied.</td></tr>"
    kpi_block = (
        "<table><thead><tr><th>KPI</th><th class='num'>Target</th><th class='num'>Actual</th>"
        "<th class='num'>Delta vs target</th><th>Status</th><th>Class</th></tr></thead>"
        + "<tbody>" + tbody + "</tbody></table>"
    )

    diffs = _diff_rows(b, previous)
    diff_block = ""
    if diffs:
        drows = "".join(
            "<tr>" + cell(d["label"]) + cell(d["previous"], True) + cell(d["actual"], True)
            + f"<td class='num'>{esc(_fmt(d['delta']))}"
            + (f" ({d['delta_pct']:+.1f}%)" if d["delta_pct"] is not None else "") + "</td></tr>"
            for d in diffs
        )
        diff_block = ("<h2>Changes since previous report</h2><table><thead><tr><th>Metric</th>"
                      "<th class='num'>Previous</th><th class='num'>Current</th><th class='num'>Change</th>"
                      f"</tr></thead><tbody>{drows}</tbody></table>")

    section_blocks: List[str] = []
    for section in b.get("sections") or []:
        if _norm_id(str(section.get("id") or "")) == "scoreboard":
            continue  # rendered above as the KPI table
        title = section.get("title") or _norm_id(str(section.get("id") or "Section")).replace("-", " ").title()
        parts = [f"<h2>{esc(title)}</h2>"]
        if section.get("summary"):
            parts.append(f"<p>{esc(str(section['summary']))}</p>")
        for finding in section.get("findings") or []:
            sev = esc(str(finding.get("severity") or "medium").upper())
            parts.append(f"<p><strong>[{sev}] {esc(str(finding.get('title', 'Finding')))}</strong> — "
                         f"{esc(str(finding.get('detail', '')))}</p>")
        section_blocks.append("\n".join(parts))

    recs = b.get("recommendations") or []
    rec_block = ""
    if recs:
        items = []
        for r in recs:
            bits = [f"<strong>{esc(str(r.get('title')))}</strong>"]
            if r.get("impact"):
                bits.append(f"Impact: {esc(str(r['impact']))}.")
            if r.get("effort"):
                bits.append(f"Effort: {esc(str(r['effort']))}.")
            if r.get("kpi"):
                bits.append(f"Moves: {esc(str(r['kpi']))}.")
            if r.get("detail"):
                bits.append(esc(str(r["detail"])))
            items.append("<li>" + " ".join(bits) + "</li>")
        rec_block = "<h2>Recommendations</h2><ol>" + "".join(items) + "</ol>"

    gaps = b.get("gaps") or []
    gap_block = ""
    if gaps:
        gap_block = ('<h2>Not measured / gaps</h2><div class="callout"><ul>'
                     + "".join(f"<li>{esc(str(g))}</li>" for g in gaps) + "</ul></div>")

    meta_parts = [
        f"Profile: {esc(f['profile_title'])}",
        f"Status: {esc(str(f.get('status')))}",
        f"Window: {esc(str(f.get('current_window') or ''))}"
        + (f" vs {esc(str(f.get('comparison_window')))}" if f.get("comparison_window") else ""),
    ]
    if f.get("domain"):
        meta_parts.append(f"Property: {esc(str(f['domain']))}")
    if f.get("audience"):
        meta_parts.append(f"Audience: {esc(str(f['audience']))}")

    title_text = f"{f.get('title') or f['profile_title']} — {f.get('client', '')}"
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>{esc(title_text)} ({esc(str(f.get('status')))})</title>
<style>{_css(brand['primary'], brand['accent'])}</style></head>
<body>
<header class="hero"><div>{esc(brand['name'])}</div><h1>{esc(title_text)}</h1>
<div class="meta">{' · '.join(meta_parts)}</div></header>
<main>
<h2>Scoreboard</h2>
{kpi_block}
{diff_block}
{chr(10).join(section_blocks)}
{rec_block}
{gap_block}
</main>
<footer>Rendered by agency-reporting renderer v{RENDERER_VERSION}. “Not measured” means no source
answered — never zero. Every delta is computed by the renderer from the bundle; re-run the source
commands to reproduce. Status: {esc(str(f.get('status')))}.</footer>
</body></html>
"""


def render_csv(bundle: Dict[str, Any]) -> str:
    b = _enrich(bundle)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["metric_id", "label", "section", "target", "actual", "previous",
                     "delta_pct_vs_target", "status", "unit", "evidence_class", "source", "window"])
    for m in b["metrics"]:
        writer.writerow([
            m.get("id", ""), m.get("label", ""), m.get("section", ""),
            "" if m.get("target") is None else m.get("target"),
            "" if m.get("actual") is None else m.get("actual"),
            "" if m.get("previous") is None else m.get("previous"),
            "" if m.get("delta_pct") is None else m["delta_pct"],
            m["status"], m.get("unit", ""), m["class"], m.get("source", ""), m.get("window", ""),
        ])
    return buf.getvalue()


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Render an agency report bundle to HTML / Markdown / CSV.")
    parser.add_argument("bundle", help="Path to report-bundle.json")
    parser.add_argument("--out-dir", default=None, help="Output directory (default: <bundle dir>/report)")
    parser.add_argument("--previous", default=None, help="Previous report-bundle.json for a changes section")
    parser.add_argument("--formats", default="html,md,csv", help="Comma list: html, md, csv (default: all)")
    parser.add_argument("--strict", action="store_true", help="Fail when profile sections are missing")
    args = parser.parse_args(argv)

    bundle_path = Path(args.bundle)
    if not bundle_path.exists():
        print(json.dumps({"ok": False, "errors": [f"bundle not found: {bundle_path}"], "warnings": [], "files": []}, indent=2))
        return 1
    bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
    previous = json.loads(Path(args.previous).read_text(encoding="utf-8")) if args.previous else None

    errors, warnings = validate_bundle(bundle, strict=args.strict)
    if errors:
        print(json.dumps({"ok": False, "errors": errors, "warnings": warnings, "files": []}, indent=2))
        return 1

    enriched = _enrich(bundle)
    frame = _frame(enriched)
    out_dir = Path(args.out_dir) if args.out_dir else bundle_path.parent / "report"
    out_dir.mkdir(parents=True, exist_ok=True)
    slug = _norm_id(str(frame.get("client") or "report"))
    files: List[str] = []
    formats = {f.strip().lower() for f in args.formats.split(",") if f.strip()}

    if "md" in formats:
        p = out_dir / f"{slug}-report.md"
        p.write_text(render_markdown(enriched, previous), encoding="utf-8")
        files.append(str(p))
    if "html" in formats:
        p = out_dir / f"{slug}-report.html"
        p.write_text(render_html(enriched, previous), encoding="utf-8")
        files.append(str(p))
    if "csv" in formats:
        p = out_dir / f"{slug}-kpis.csv"
        with p.open("w", encoding="utf-8", newline="") as fh:
            fh.write(render_csv(enriched))
        files.append(str(p))

    print(json.dumps({"ok": True, "errors": [], "warnings": warnings, "files": files,
                      "profile": frame.get("profile"), "status": frame.get("status")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
