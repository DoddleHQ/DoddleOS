import zipfile
from pathlib import Path

import pytest

from doddle_seo.gsc import gsc_import_envelope, load_export

FIXTURES = Path(__file__).parent / "fixtures"


def _xlsx_bytes(rows):
    """Minimal XLSX writer (sharedStrings-free, inline strings)."""
    def cell(ref, value):
        return (
            f'<c r="{ref}" t="inlineStr"><is><t>{value}</t></is></c>'
        )

    xml_rows = []
    for r, row in enumerate(rows, start=1):
        cells = []
        for c, value in enumerate(row):
            col = ""
            n = c + 1
            while n:
                n, rem = divmod(n - 1, 26)
                col = chr(65 + rem) + col
            cells.append(cell(f"{col}{r}", value))
        xml_rows.append(f'<row r="{r}">{"".join(cells)}</row>')

    sheet = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        f'<sheetData>{"".join(xml_rows)}</sheetData></worksheet>'
    )
    import io

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("xl/worksheets/sheet1.xml", sheet)
    return buffer.getvalue()


def test_gsc_csv_export_is_parsed_and_totals_row_dropped():
    rows, notes = load_export(str(FIXTURES / "gsc_queries_export.csv"))
    assert len(rows) == 4  # the Totals row is not a query
    assert rows[0]["query"] == "crm software"
    assert rows[0]["clicks"] == 40
    assert rows[0]["position"] == 6.2
    assert rows[0]["ctr"] == pytest.approx(0.05)
    assert not any(r["query"] == "Totals" for r in rows)


def test_gsc_import_computes_totals_and_signals():
    env = gsc_import_envelope(str(FIXTURES / "gsc_queries_export.csv"), window="last 28 days")
    assert env["ok"] is True
    assert env["totals"]["clicks"] == 77
    assert env["totals"]["impressions"] == 2040
    assert env["totals"]["ctr"] == pytest.approx(77 / 2040, rel=1e-6)
    signal_ids = {s["id"] for s in env["signals"]}
    assert {"gsc.clicks", "gsc.impressions", "gsc.ctr", "gsc.position"} <= signal_ids
    assert env["source"]["window"] == "last 28 days"
    assert env["source"]["method"] == "gsc-import-1"


def test_gsc_import_flags_ctr_anomaly_and_striking_distance():
    env = gsc_import_envelope(str(FIXTURES / "gsc_queries_export.csv"))
    anomalies = env["checks"]["ctr_anomalies"]
    # 'crm pricing' ranks at 4.8 with CTR 3.4% below the site CTR of ~3.77%
    assert any(a["query"] == "crm pricing" for a in anomalies)
    # 'crm software' ranks at 6.2, outside the position<=5 band
    assert not any(a["query"] == "crm software" for a in anomalies)
    striking = {s["query"] for s in env["checks"]["striking_distance"]}
    assert "best crm" in striking and "crm reviews" in striking
    assert "crm pricing" not in striking


def test_gsc_import_reports_missing_dimension_instead_of_guessing():
    env = gsc_import_envelope(str(FIXTURES / "gsc_queries_export.csv"))
    assert "page_dimension" in env["completeness"]["missing"]
    assert any("cannibalisation NOT AVAILABLE" in n for n in env["evidence"]["notes"])


def test_gsc_import_pages_export_reports_missing_query_dimension():
    env = gsc_import_envelope(str(FIXTURES / "gsc_pages_export.csv"))
    assert "query_dimension" in env["completeness"]["missing"]
    assert env["totals"]["pages"] == 4


def test_gsc_import_comparison_produces_winners_and_losers():
    env = gsc_import_envelope(
        str(FIXTURES / "gsc_queries_export.csv"),
        window="last 28 days",
        compare_path=str(FIXTURES / "gsc_prev_export.csv"),
        compare_window="previous 28 days",
    )
    assert "comparison_window" not in env["completeness"]["missing"]
    winners = [f["title"] for f in env["findings"] if f["id"] == "gsc.winner"]
    losers = [f["title"] for f in env["findings"] if f["id"] == "gsc.loser"]
    assert any("crm software" in t for t in winners)   # 30 -> 40 clicks
    assert any("crm reviews" in t for t in losers)    # 9 -> 5 clicks
    # A query that gained clicks is never reported as a loser, and vice versa.
    assert not any("crm software" in t for t in losers)
    assert not any("crm pricing" in t for t in losers)   # gained +2
    assert not any("crm reviews" in t for t in winners)   # lost -4


def test_gsc_import_reads_xlsx_export(tmp_path):
    path = tmp_path / "export.xlsx"
    path.write_bytes(_xlsx_bytes([
        ["Top queries", "", "", "", ""],
        ["Query", "Clicks", "Impressions", "CTR", "Position"],
        ["crm software", "40", "800", "5%", "6.2"],
        ["crm pricing", "22", "640", "3.4%", "4.8"],
        ["Totals", "62", "1440", "4.3%", "5.5"],
    ]))
    env = gsc_import_envelope(str(path))
    assert env["ok"] is True
    assert env["totals"]["clicks"] == 62
    assert env["totals"]["impressions"] == 1440
    assert env["totals"]["rows"] == 2


def test_gsc_import_writes_canonical_rows_for_cannibalize(tmp_path):
    out = tmp_path / "rows.json"
    env = gsc_import_envelope(str(FIXTURES / "gsc_queries_export.csv"), out_path=str(out))
    assert env["ok"] is True
    payload = out.read_text(encoding="utf-8")
    assert '"rows"' in payload
    assert '"query"' in payload


def test_gsc_import_missing_file_returns_error_envelope():
    env = gsc_import_envelope(str(FIXTURES / "does_not_exist.csv"))
    assert env["ok"] is False
    assert env["error"]["message"]
    assert env["error"]["hint"]
