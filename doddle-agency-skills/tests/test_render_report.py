"""Renderer tests for agency-reporting (scripts/render_report.py)."""

import csv
import importlib.util
import json
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / ".claude" / "skills" / "agency-reporting" / "scripts" / "render_report.py"
spec = importlib.util.spec_from_file_location("render_report", SCRIPT)
rr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rr)


def monthly_bundle(**overrides):
    bundle = {
        "frame": {
            "client": "Acme",
            "profile": "monthly-seo",
            "status": "DRAFT",
            "current_window": "2026-11-01 to 2026-11-30",
            "comparison_window": "2026-10-01 to 2026-10-31",
        },
        "metrics": [
            {"id": "clicks", "label": "Organic clicks", "section": "search-performance",
             "target": 10000, "actual": 11240, "previous": 9800, "unit": "clicks",
             "class": "live", "source": "gsc.getSearchAnalytics", "window": "Nov"},
            {"id": "calls", "label": "GBP calls", "target": None, "actual": None,
             "class": "not available", "source": "gbp"},
            {"id": "cpa", "label": "Cost per lead", "target": 100, "actual": 90,
             "higher_is_better": False, "class": "third-party"},
        ],
        "sections": [
            {"id": "scoreboard", "title": "Scoreboard"},
            {"id": "search-performance", "title": "Search performance",
             "findings": [{"severity": "high", "title": "CTR anomaly", "detail": "Top-5 page, weak CTR.",
                           "evidence_class": "live"}]},
            {"id": "work-completed", "title": "Work completed"},
            {"id": "next-steps", "title": "Next steps"},
        ],
        "recommendations": [{"title": "Push striking distance", "impact": "high", "effort": "medium", "kpi": "clicks"}],
        "gaps": ["⚠️ NOT AVAILABLE — GBP insights (no export supplied)"],
    }
    bundle.update(overrides)
    return bundle


def test_valid_bundle_renders_all_formats(tmp_path):
    bundle = tmp_path / "bundle.json"
    bundle.write_text(json.dumps(monthly_bundle()))
    out = tmp_path / "report"
    assert rr.main([str(bundle), "--out-dir", str(out), "--strict"]) == 0
    assert (out / "acme-report.html").exists()
    assert (out / "acme-report.md").exists()
    assert (out / "acme-kpis.csv").exists()
    md = (out / "acme-report.md").read_text()
    assert "+12.4%" in md  # (11240-10000)/10000, computed by the renderer
    assert "Not measured" in md
    assert "NOT AVAILABLE" in md


def test_statuses_are_computed_deterministically():
    enriched = rr._enrich(monthly_bundle())
    by_id = {m["id"]: m for m in enriched["metrics"]}
    assert by_id["clicks"]["status"] == "on_track"
    assert by_id["calls"]["status"] == "not_available"
    assert by_id["cpa"]["status"] == "on_track"  # lower is better, 90 <= 100
    assert by_id["clicks"]["delta_pct"] == 12.4


def test_null_actual_is_not_zero_in_csv(tmp_path):
    rows = list(csv.DictReader(rr.render_csv(monthly_bundle()).splitlines()))
    calls = [r for r in rows if r["metric_id"] == "calls"][0]
    assert calls["actual"] == ""
    assert calls["status"] == "not_available"


def test_unknown_profile_and_bad_class_are_errors():
    bundle = monthly_bundle()
    bundle["frame"]["profile"] = "nope"
    bundle["metrics"][0]["class"] = "made-up"
    errors, _ = rr.validate_bundle(bundle)
    assert any("unknown profile" in e for e in errors)
    assert any("evidence class" in e for e in errors)


def test_missing_window_is_an_error():
    bundle = monthly_bundle()
    del bundle["frame"]["current_window"]
    errors, _ = rr.validate_bundle(bundle)
    assert any("current_window" in e for e in errors)


def test_missing_section_warns_then_fails_strict():
    bundle = monthly_bundle()
    bundle["sections"] = [s for s in bundle["sections"] if s["id"] != "work-completed"]
    errors, warnings = rr.validate_bundle(bundle, strict=False)
    assert errors == []
    assert any("work-completed" in w for w in warnings)
    errors_strict, _ = rr.validate_bundle(bundle, strict=True)
    assert any("work-completed" in e for e in errors_strict)


def test_previous_bundle_produces_diff():
    current = monthly_bundle()
    previous = monthly_bundle()
    previous["metrics"][0]["actual"] = 9800
    md = rr.render_markdown(current, previous)
    assert "Changes since previous report" in md
    assert "9800" in md and "11240" in md


def test_html_escapes_finding_text_and_has_no_external_assets():
    bundle = monthly_bundle()
    bundle["sections"][1]["findings"][0]["detail"] = "<script>alert(1)</script> & \"quotes\""
    html = rr.render_html(bundle)
    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;" in html
    assert "http://" not in html and "https://" not in html
    assert "@media print" in html


def test_brand_color_fallback_for_invalid_hex():
    bundle = monthly_bundle()
    bundle["frame"]["brand"] = {"primary": "red", "accent": "#2563eb"}
    frame = rr._frame(bundle)
    assert frame["brand"]["primary"] == "#111827"
    assert frame["brand"]["accent"] == "#2563eb"


def test_cli_missing_bundle_returns_error(tmp_path, capsys):
    assert rr.main([str(tmp_path / "nope.json")]) == 1
    out = json.loads(capsys.readouterr().out)
    assert out["ok"] is False
    assert out["errors"]
