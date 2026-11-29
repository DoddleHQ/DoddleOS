"""Import a Google Search Console Performance export into canonical rows and checks.

Method ``gsc-import-1``
-------------------------
Reads what a person actually downloads from Search Console (Performance → Export) and turns
it into the canonical row shape the rest of the toolkit consumes:

    {"rows": [{"query": ..., "page": ..., "clicks": ..., "impressions": ..., "ctr": ..., "position": ...}]}

Formats accepted (stdlib only):

* **CSV** — the GSC export is a multi-section file: a section label row, a header row, data
  rows, then a ``Totals`` row. Section labels, the ``Totals`` row, and repeated header rows
  are all handled.
* **XLSX** — GSC exports one sheet per dimension (Queries, Pages, Countries, Devices). This
  module reads the workbook with ``zipfile`` + ``xml`` and keeps the sheets that carry a
  query/page dimension.
* **JSON** — already-canonical rows (same shape as ``--out``).

Normalisation rules:

* Header aliases are matched case-insensitively ("Top queries", "Query", "Click", "Avg position"...).
* A missing column stays ``None`` (**not measured**), never ``0``.
* ``CTR`` is stored as a fraction ("1.25%" -> ``0.0125``).
* ``Totals`` rows are dropped — they are a summary, not a query.

What this cannot see, and says so:

* A **Queries** export has no page, so cannibalisation is NOT AVAILABLE.
* A **Pages** export has no query, so striking distance per query is NOT AVAILABLE.
* A single window means no winners/losers; pass ``--compare`` for that.
"""

from __future__ import annotations

import csv
import datetime
import io
import json
import re
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from . import DATA_VERSION, SCORING_VERSION, TOOLKIT_VERSION
from .clustering import cannibalize
from .envelope import (
    CURRENT,
    DETERMINISTIC,
    HEURISTIC,
    LIVE,
    Finding,
    Signal,
    error_envelope,
    make_envelope,
)

GSC_IMPORT_SCORING = "gsc-import-1"

CANONICAL_FIELDS = ("query", "page", "clicks", "impressions", "ctr", "position")

HEADER_ALIASES = {
    "query": "query", "queries": "query", "top queries": "query", "search query": "query",
    "page": "page", "pages": "page", "top pages": "page", "landing page": "page",
    "landing page url": "page", "url": "page", "top urls": "page",
    "clicks": "clicks", "click": "clicks", "total clicks": "clicks", "no. of clicks": "clicks",
    "impressions": "impressions", "impression": "impressions", "total impressions": "impressions",
    "no. of impressions": "impressions",
    "ctr": "ctr", "click through rate": "ctr", "click-through rate": "ctr", "clickthrough rate": "ctr",
    "position": "position", "average position": "position", "avg. position": "position",
    "avg position": "position", "avg pos": "position",
}

DATA_HEADERS = {"clicks", "impressions", "ctr", "position"}
DIMENSION_HEADERS = {"query", "page"}
TOTALS_LABELS = {"totals", "total"}


# --------------------------------------------------------------------------- parsing


def _cell_key(cell: str) -> str:
    return re.sub(r"\s+", " ", str(cell or "").strip().lower())


def _is_header(row: List[str]) -> Optional[Dict[str, int]]:
    """Return {canonical_name: column_index} if this row looks like a header."""
    mapping: Dict[str, int] = {}
    for index, cell in enumerate(row):
        canonical = HEADER_ALIASES.get(_cell_key(cell))
        if canonical and canonical not in mapping:
            mapping[canonical] = index
    has_data = bool(mapping.keys() & DATA_HEADERS)
    has_dimension = bool(mapping.keys() & DIMENSION_HEADERS)
    if has_data and has_dimension:
        return mapping
    return None


def _parse_number(value: Any) -> Optional[float]:
    if value is None:
        return None
    text = str(value).strip().replace(",", "")
    if not text or text.lower() in {"n/a", "-", "—"}:
        return None
    percent = text.endswith("%")
    if percent:
        text = text[:-1].strip()
    try:
        number = float(text)
    except ValueError:
        return None
    if percent:
        number = number / 100.0
    return number


def _section_rows(headers: List[str], data_rows: List[List[str]]) -> List[Dict[str, Any]]:
    mapping = _is_header(headers)
    if not mapping:
        return []
    out: List[Dict[str, Any]] = []
    for row in data_rows:
        if not any(str(c).strip() for c in row):
            continue
        first = _cell_key(row[0]) if row else ""
        if first in TOTALS_LABELS:
            continue
        record: Dict[str, Any] = {}
        for field in CANONICAL_FIELDS:
            index = mapping.get(field)
            raw = row[index] if index is not None and index < len(row) else None
            if field in ("clicks", "impressions", "position"):
                record[field] = _parse_number(raw)
            elif field == "ctr":
                record[field] = _parse_number(raw)
            else:
                text = str(raw).strip() if raw is not None else ""
                record[field] = text or None
        if record.get("query") is None and record.get("page") is None:
            continue
        out.append(record)
    return out


def _read_csv_sections(path: str) -> List[Dict[str, Any]]:
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    reader = csv.reader(io.StringIO(text))
    sections: List[Dict[str, Any]] = []
    current_headers: Optional[List[str]] = None
    current_rows: List[List[str]] = []
    label: Optional[str] = None

    def flush() -> None:
        if current_headers is not None:
            rows = _section_rows(current_headers, current_rows)
            if rows:
                sections.append({"label": label, "rows": rows})

    for row in reader:
        if not row or all(not str(c).strip() for c in row):
            continue
        if _is_header(row):
            flush()
            current_headers = row
            current_rows = []
            continue
        if current_headers is None:
            # A section label row: "Top queries", "Queries", "Pages"...
            label = str(row[0]).strip()
            continue
        current_rows.append(row)
    flush()
    return sections


def _xlsx_sheets(path: str) -> List[Tuple[str, List[List[str]]]]:
    """Minimal XLSX reader: shared strings + first worksheet grid. stdlib only."""
    import xml.etree.ElementTree as ET

    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(path) as archive:
        shared: List[str] = []
        if "xl/sharedStrings.xml" in archive.namelist():
            root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
            for si in root.findall("m:si", ns):
                shared.append("".join(t.text or "" for t in si.iter(f"{{{ns['m']}}}t")))
        sheet_names = sorted(n for n in archive.namelist() if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", n))
        out: List[Tuple[str, List[List[str]]]] = []
        for name in sheet_names:
            root = ET.fromstring(archive.read(name))
            grid: List[List[str]] = []
            for row_el in root.iter(f"{{{ns['m']}}}row"):
                cells: Dict[int, str] = {}
                for cell in row_el.findall("m:c", ns):
                    ref = cell.get("r") or ""
                    letters = "".join(ch for ch in ref if ch.isalpha())
                    column = 0
                    for ch in letters.upper():
                        column = column * 26 + (ord(ch) - 64)
                    column -= 1
                    cell_type = cell.get("t")
                    if cell_type == "inlineStr":
                        text = "".join(t.text or "" for t in cell.iter(f"{{{ns['m']}}}t"))
                    else:
                        value_el = cell.find("m:v", ns)
                        raw = value_el.text if value_el is not None else None
                        if raw is None:
                            text = ""
                        elif cell_type == "s":
                            index = int(raw)
                            text = shared[index] if 0 <= index < len(shared) else ""
                        else:
                            text = raw
                    cells[column] = text
                width = (max(cells) + 1) if cells else 0
                grid.append([cells.get(i, "") for i in range(width)])
            out.append((name, grid))
    return out


def _read_xlsx_sections(path: str) -> List[Dict[str, Any]]:
    sections: List[Dict[str, Any]] = []
    for name, grid in _xlsx_sheets(path):
        headers: Optional[List[str]] = None
        rows: List[List[str]] = []
        label: Optional[str] = None
        for row in grid:
            if _is_header(row):
                if headers is not None:
                    parsed = _section_rows(headers, rows)
                    if parsed:
                        sections.append({"label": label, "rows": parsed})
                headers = row
                rows = []
                continue
            if headers is None:
                if row and str(row[0]).strip():
                    label = str(row[0]).strip()
                continue
            rows.append(row)
        if headers is not None:
            parsed = _section_rows(headers, rows)
            if parsed:
                sections.append({"label": label, "rows": parsed})
    return sections


def _read_json_rows(path: str) -> List[Dict[str, Any]]:
    text = Path(path).read_text(encoding="utf-8")
    data = json.loads(text)
    if isinstance(data, dict):
        data = data.get("rows", [])
    if not isinstance(data, list):
        raise ValueError("JSON file must be a list of rows or {\"rows\": [...]}")
    rows: List[Dict[str, Any]] = []
    for record in data:
        row = {field: record.get(field) for field in CANONICAL_FIELDS}
        for field in ("clicks", "impressions", "position"):
            row[field] = _parse_number(row.get(field))
        row["ctr"] = _parse_number(row.get("ctr"))
        rows.append(row)
    return rows


def load_export(path: str) -> Tuple[List[Dict[str, Any]], List[str]]:
    """Return (canonical rows, notes). Raises ValueError on an unusable file."""
    suffix = Path(path).suffix.lower()
    notes: List[str] = []
    if suffix in {".json"}:
        return _read_json_rows(path), notes
    if suffix == ".xlsx":
        sections = _read_xlsx_sections(path)
    elif suffix in {".csv", ".tsv", ".txt"}:
        sections = _read_csv_sections(path)
    else:
        # Unknown extension: try CSV, then JSON.
        try:
            sections = _read_csv_sections(path)
        except csv.Error:
            sections = []
        if not sections:
            return _read_json_rows(path), notes
    rows: List[Dict[str, Any]] = []
    for section in sections:
        rows.extend(section["rows"])
    if not rows:
        raise ValueError("no query/page rows found in the export")
    if len(sections) > 1:
        notes.append(f"export contained {len(sections)} sections; all query/page sections were merged")
    return rows, notes


# --------------------------------------------------------------------------- checks


def _totals(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    clicks = sum(r["clicks"] for r in rows if r.get("clicks") is not None)
    impressions = sum(r["impressions"] for r in rows if r.get("impressions") is not None)
    weighted_position = None
    if impressions > 0:
        position_sum = 0.0
        position_weight = 0.0
        for row in rows:
            if row.get("position") is not None and row.get("impressions") is not None:
                position_sum += row["position"] * row["impressions"]
                position_weight += row["impressions"]
        if position_weight > 0:
            weighted_position = round(position_sum / position_weight, 2)
    ctr = (clicks / impressions) if impressions else None
    return {
        "rows": len(rows),
        "clicks": clicks,
        "impressions": impressions,
        "ctr": ctr,
        "position": weighted_position,
        "queries": len({r["query"] for r in rows if r.get("query")}),
        "pages": len({r["page"] for r in rows if r.get("page")}),
    }


def _ctr_anomalies(rows: List[Dict[str, Any]], site_ctr: Optional[float]) -> List[Dict[str, Any]]:
    """Strong rank, weak CTR -> a snippet problem, not a ranking problem."""
    if site_ctr is None:
        return []
    out: List[Dict[str, Any]] = []
    for row in rows:
        position = row.get("position")
        ctr = row.get("ctr")
        if position is None or ctr is None:
            continue
        if position <= 5 and ctr < site_ctr:
            out.append({
                "query": row.get("query"),
                "page": row.get("page"),
                "position": position,
                "ctr": round(ctr, 6),
                "site_ctr": site_ctr,
                "impressions": row.get("impressions"),
            })
    out.sort(key=lambda r: (r["position"], -(r["impressions"] or 0)))
    return out


def _striking_distance(rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Position 8-20: one push from page one."""
    out: List[Dict[str, Any]] = []
    for row in rows:
        position = row.get("position")
        if position is None or not (8 <= position <= 20):
            continue
        out.append({
            "query": row.get("query"),
            "page": row.get("page"),
            "position": position,
            "clicks": row.get("clicks"),
            "impressions": row.get("impressions"),
        })
    out.sort(key=lambda r: (r["position"], -(r["impressions"] or 0)))
    return out


def _winners_losers(
    current: List[Dict[str, Any]],
    comparison: List[Dict[str, Any]],
) -> Dict[str, List[Dict[str, Any]]]:
    def index(rows: List[Dict[str, Any]]) -> Dict[tuple, Dict[str, Any]]:
        out: Dict[tuple, Dict[str, Any]] = {}
        for row in rows:
            key = (row.get("query"), row.get("page"))
            out[key] = row
        return out

    current_map = index(current)
    comparison_map = index(comparison)
    deltas: List[Dict[str, Any]] = []
    for key, row in current_map.items():
        base = comparison_map.get(key)
        if base is None:
            continue
        current_clicks = row.get("clicks") or 0.0
        base_clicks = base.get("clicks") or 0.0
        current_impressions = row.get("impressions") or 0.0
        base_impressions = base.get("impressions") or 0.0
        deltas.append({
            "query": key[0],
            "page": key[1],
            "click_delta": round(current_clicks - base_clicks, 2),
            "impression_delta": round(current_impressions - base_impressions, 2),
        })
    # Sign-filtered: a query that gained clicks is never reported as a loser, and the
    # other way round. Otherwise a positive delta renders as "lost N clicks".
    winners = sorted((d for d in deltas if d["click_delta"] > 0), key=lambda d: -d["click_delta"])[:10]
    losers = sorted((d for d in deltas if d["click_delta"] < 0), key=lambda d: d["click_delta"])[:10]
    return {"winners": winners, "losers": losers, "compared": len(deltas)}


# --------------------------------------------------------------------------- envelope


def gsc_import_envelope(
    export_path: str,
    *,
    window: Optional[str] = None,
    compare_path: Optional[str] = None,
    compare_window: Optional[str] = None,
    out_path: Optional[str] = None,
) -> Dict[str, Any]:
    target = export_path
    try:
        rows, notes = load_export(export_path)
    except FileNotFoundError:
        return error_envelope("gsc-import", export_path, f"export not found: {export_path}",
                              "point at a Search Console Performance export (CSV or XLSX)")
    except (ValueError, csv.Error) as exc:
        return error_envelope("gsc-import", export_path, str(exc),
                              "expected a Search Console export: CSV/XLSX with a query or page dimension, or JSON rows")

    totals = _totals(rows)
    missing: List[str] = []
    signals: List[Signal] = []
    findings: List[Finding] = []

    signals.append(Signal("gsc.clicks", float(totals["clicks"]), float(totals["clicks"]), LIVE,
                          {"source": "gsc_export", "window": window, "rows": totals["rows"]}))
    signals.append(Signal("gsc.impressions", float(totals["impressions"]), float(totals["impressions"]), LIVE,
                          {"source": "gsc_export", "window": window}))
    if totals["ctr"] is not None:
        signals.append(Signal("gsc.ctr", totals["ctr"], 1.0, DETERMINISTIC,
                              {"source": "gsc_export", "detail": "clicks / impressions"}))
    if totals["position"] is not None:
        signals.append(Signal("gsc.position", totals["position"], 100.0, DETERMINISTIC,
                              {"detail": "impression-weighted mean position"}))
    signals.append(Signal("gsc.rows", float(totals["rows"]), float(totals["rows"]), DETERMINISTIC,
                          {"queries": totals["queries"], "pages": totals["pages"]}))

    anomalies = _ctr_anomalies(rows, totals["ctr"])
    signals.append(Signal("gsc.ctr_anomalies", float(len(anomalies)), float(len(rows)), HEURISTIC,
                          {"rule": "position <= 5 and CTR below the site CTR",
                           "examples": anomalies[:10]}))
    for item in anomalies[:10]:
        findings.append(Finding(
            "gsc.ctr_anomaly", 0, "high" if (item["position"] or 99) <= 3 else "medium", "low", 8.0,
            f"CTR below site average at position {item['position']}",
            f"'{item['query'] or item['page']}' ranks at {item['position']} with CTR "
            f"{round((item['ctr'] or 0) * 100, 2)}% vs site {round((item['site_ctr'] or 0) * 100, 2)}% — "
            "a snippet problem, not a ranking problem.",
            pages=[item["page"]] if item.get("page") else [],
        ))

    striking = _striking_distance(rows)
    signals.append(Signal("gsc.striking_distance", float(len(striking)), float(len(rows)), HEURISTIC,
                          {"rule": "position between 8 and 20", "examples": striking[:10]}))
    for item in striking[:10]:
        findings.append(Finding(
            "gsc.striking_distance", 0, "medium", "medium", 5.0,
            f"Striking distance: position {item['position']}",
            f"'{item['query'] or item['page']}' sits at position {item['position']} "
            f"with {item['impressions']} impressions — one push from page one.",
            pages=[item["page"]] if item.get("page") else [],
        ))

    if totals["queries"] and totals["pages"]:
        try:
            payload = cannibalize(rows)
            signals.append(Signal("gsc.cannibalising_queries", float(payload["totals"]["cannibalizing"]),
                                  float(payload["totals"]["queries"]), DETERMINISTIC,
                                  {"detail": "method cannibal-1",
                                   "affected_percent": payload["totals"]["affected_percent"]}))
            for split in payload["splits"][:10]:
                findings.append(Finding(
                    "gsc.cannibalisation", 0, "medium", "medium", 6.0,
                    f"Query '{split['query']}' splits across {len(split['pages'])} pages",
                    f"Top page holds {split.get('top_share_percent')}% of recorded impressions"
                    + (" — contested." if split.get("contested") else "."),
                    pages=list(split["pages"]),
                ))
        except ValueError as exc:
            notes.append(f"cannibalisation skipped: {exc}")
    else:
        missing.append("page_dimension" if totals["queries"] else "query_dimension")
        notes.append(
            "cannibalisation NOT AVAILABLE: this export carries "
            + ("queries without pages" if totals["queries"] else "pages without queries")
            + " — export both dimensions or use the Search Console API"
        )

    if compare_path:
        try:
            comparison_rows, compare_notes = load_export(compare_path)
            notes.extend(f"comparison: {n}" for n in compare_notes)
            movement = _winners_losers(rows, comparison_rows)
            signals.append(Signal("gsc.compared_rows", float(movement["compared"]), float(len(rows)), DETERMINISTIC,
                                  {"comparison_window": compare_window}))
            for item in movement["winners"][:5]:
                findings.append(Finding(
                    "gsc.winner", 0, "low", "low", 1.0,
                    f"{item['query'] or item['page']}: gained {item['click_delta']} clicks",
                    f"'{item['query'] or item['page']}' gained {item['click_delta']} clicks and "
                    f"{item['impression_delta']} impressions versus {compare_window or 'the comparison window'}.",
                    pages=[item["page"]] if item.get("page") else [],
                ))
            for item in movement["losers"][:5]:
                findings.append(Finding(
                    "gsc.loser", 0, "medium", "medium", 4.0,
                    f"{item['query'] or item['page']}: lost {abs(item['click_delta'])} clicks",
                    f"'{item['query'] or item['page']}' lost {abs(item['click_delta'])} clicks versus "
                    f"{compare_window or 'the comparison window'} — check for a ranking or seasonality change.",
                    pages=[item["page"]] if item.get("page") else [],
                ))
        except (FileNotFoundError, ValueError, csv.Error) as exc:
            missing.append("comparison_export")
            notes.append(f"comparison export unusable: {exc}")
    else:
        missing.append("comparison_window")
        notes.append("winners/losers NOT AVAILABLE: pass --compare with the previous window's export")

    if out_path:
        Path(out_path).write_text(json.dumps({"rows": rows}, indent=2, ensure_ascii=False), encoding="utf-8")
        notes.append(f"canonical rows written to {out_path} (feed to `dseo cannibalize`)")

    envelope = make_envelope(
        "gsc-import",
        target,
        toolkit_version=TOOLKIT_VERSION,
        scoring_version=GSC_IMPORT_SCORING,
        data_version=DATA_VERSION,
        evidence_stamp=CURRENT,
        pages_ok=len(rows),
        notes=notes + ["search data is a user-supplied Search Console export; this command does not refresh it"],
        missing=missing,
        signal_count=len(signals),
        signal_total=len(signals),
        signals=signals,
        findings=findings,
    )
    envelope["source"] = {
        "file": export_path,
        "window": window,
        "comparison_file": compare_path,
        "comparison_window": compare_window,
        "method": GSC_IMPORT_SCORING,
    }
    envelope["totals"] = totals
    envelope["checks"] = {
        "ctr_anomalies": anomalies[:50],
        "striking_distance": striking[:50],
    }
    return envelope
