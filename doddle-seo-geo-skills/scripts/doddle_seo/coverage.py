"""Coverage reconciliation: every sellable item must map to a page.

Method ``coverage-1``
---------------------
Reads an **inventory** (the products or services a business actually sells) and a **coverage
ledger** (one row per item saying where it is handled), then checks that nothing was dropped.

Inventory: CSV or JSON rows. Any of ``name``, ``title``, ``handle``, ``id`` or ``sku`` is used.
A JSON file may be a list of rows or an object with a ``rows`` / ``items`` / ``products`` /
``services`` array.

Ledger: CSV with ``name`` (required; ``a|b`` lists aliases), ``status``
(``dedicated`` | ``merged`` | ``pending``), ``target`` (required for ``merged``), and optional
``reason``, ``priority`` and ``id``. A ledger row matches an inventory row when any normalised
name/handle/id/slug is shared, so 50 services can map onto 12 pages - but every one of the 50
must appear in the ledger.

There is **no** ``excluded`` status by design: an item that is still sold must map to a page
(``dedicated``) or to a section of one (``merged``). To retire an item, remove it from the
inventory instead.
"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

from . import DATA_VERSION, TOOLKIT_VERSION
from .envelope import CURRENT, DETERMINISTIC, Finding, Signal, error_envelope, make_envelope

COVERAGE_SCORING = "coverage-1"

ALLOWED_STATUS = {"dedicated", "merged", "pending"}
INVENTORY_KEYS = ("name", "title", "handle", "id", "sku")
LEDGER_KEYS = ("name", "id", "target")


def _norm(value: Any) -> str:
    s = str(value or "").lower().replace("&", " and ")
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    return s


def _slug(value: str) -> str:
    return _norm(str(value).rstrip("/").split("/")[-1])


def _candidates(row: Dict[str, Any], keys: Tuple[str, ...]) -> Set[str]:
    out: Set[str] = set()
    for key in keys:
        if row.get(key) is None:
            continue
        for part in str(row[key]).split("|"):
            if key == "target":
                slug = _slug(part)
                if slug:
                    out.add(slug)
            n = _norm(part)
            if n:
                out.add(n)
    return out


def _read_table(path: str) -> List[Dict[str, Any]]:
    p = Path(path)
    if p.suffix.lower() == ".json":
        data = json.loads(p.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            for key in ("rows", "items", "products", "services"):
                if isinstance(data.get(key), list):
                    data = data[key]
                    break
            else:
                raise ValueError("JSON object must hold a rows/items/products/services array")
        if not isinstance(data, list):
            raise ValueError("JSON must be a list of rows or an object with a rows array")
        return [dict(r) for r in data if isinstance(r, dict)]
    with open(p, encoding="utf-8-sig", newline="") as fh:
        return [dict(r) for r in csv.DictReader(fh)]


def _label(row: Dict[str, Any]) -> str:
    for key in ("name", "title", "handle", "id", "sku"):
        if str(row.get(key) or "").strip():
            return str(row[key]).strip()
    return "(unnamed)"


def coverage_envelope(inventory_path: str, ledger_path: str) -> Dict[str, Any]:
    try:
        inventory = _read_table(inventory_path)
    except FileNotFoundError:
        return error_envelope("coverage", inventory_path, f"inventory not found: {inventory_path}",
                              "pass a CSV/JSON list of the products or services sold")
    except (ValueError, json.JSONDecodeError) as exc:
        return error_envelope("coverage", inventory_path, str(exc),
                              "expected CSV rows or JSON rows with name/title/handle/id")
    try:
        ledger = _read_table(ledger_path)
    except FileNotFoundError:
        return error_envelope("coverage", ledger_path, f"ledger not found: {ledger_path}",
                              "create the ledger: one row per item with name,status,target")
    except (ValueError, json.JSONDecodeError) as exc:
        return error_envelope("coverage", ledger_path, str(exc),
                              "expected a CSV with name,status,target columns")

    ledger_keys = [_candidates(row, LEDGER_KEYS) for row in ledger]
    hits = [0] * len(ledger)
    unaccounted: List[str] = []
    status_counts = {"dedicated": 0, "merged": 0, "pending": 0}
    invalid: List[str] = []
    merged_without_target: List[str] = []
    shared: List[str] = []

    for item in inventory:
        cands = _candidates(item, INVENTORY_KEYS)
        match = next((i for i, keys in enumerate(ledger_keys) if cands & keys), None)
        if match is None:
            unaccounted.append(_label(item))
            continue
        hits[match] += 1
        row = ledger[match]
        status = str(row.get("status") or "pending").strip().lower()
        if status not in ALLOWED_STATUS:
            invalid.append(f"{_label(row)}: {status}")
            status = "pending"
        if status == "merged" and not str(row.get("target") or "").strip():
            merged_without_target.append(_label(row))
            status = "pending"
        status_counts[status] += 1

    for i, n in enumerate(hits):
        if n > 1:
            shared.append(f"{_label(ledger[i])} ({n} items)")

    orphans = [_label(ledger[i]) for i, n in enumerate(hits) if n == 0]
    pending = status_counts["pending"] + len(unaccounted)
    gate_passed = bool(inventory) and not unaccounted and pending == 0 \
        and not invalid and not merged_without_target

    findings: List[Finding] = []
    if not inventory:
        findings.append(Finding("coverage.empty_inventory", 0, "high", "high", 3.0,
                                "No inventory rows",
                                "The inventory is empty, so coverage cannot be proven. Export the full offering list first."))
    if unaccounted:
        findings.append(Finding("coverage.unaccounted", 0, "high", "high", 9.0,
                                f"{len(unaccounted)} item(s) missing from the ledger",
                                "Items with no ledger row: " + ", ".join(unaccounted[:10])
                                + (" ..." if len(unaccounted) > 10 else "")
                                + ". Every sellable item needs a dedicated or merged page."))
    if status_counts["pending"] or invalid or merged_without_target:
        findings.append(Finding("coverage.pending", 0, "medium", "high", 6.0,
                                f"{pending} item(s) not decided",
                                "Pending rows, invalid statuses or merged rows without a target must be resolved."))
    if orphans:
        findings.append(Finding("coverage.orphan_rows", 0, "low", "medium", 2.0,
                                f"{len(orphans)} ledger row(s) match nothing",
                                "Stale ledger rows: " + ", ".join(orphans[:10]) + "."))
    if shared:
        findings.append(Finding("coverage.shared_pages", 0, "low", "low", 1.0,
                                f"{len(shared)} page(s) serve several items",
                                "Expected for merged pages; confirm each is a real section: " + ", ".join(shared[:8]) + "."))

    signals = [
        Signal("coverage.items", float(len(inventory)), float(len(inventory)), DETERMINISTIC,
               {"inventory": inventory_path}),
        Signal("coverage.dedicated", float(status_counts["dedicated"]), float(len(inventory)), DETERMINISTIC),
        Signal("coverage.merged", float(status_counts["merged"]), float(len(inventory)), DETERMINISTIC),
        Signal("coverage.unaccounted", float(len(unaccounted)), float(len(inventory)), DETERMINISTIC,
               {"examples": unaccounted[:10]}),
        Signal("coverage.pending", float(pending), float(len(inventory)), DETERMINISTIC),
        Signal("coverage.orphan_rows", float(len(orphans)), float(len(ledger)), DETERMINISTIC),
        Signal("coverage.ledger_rows", float(len(ledger)), float(len(ledger)), DETERMINISTIC),
    ]

    envelope = make_envelope(
        "coverage",
        inventory_path,
        toolkit_version=TOOLKIT_VERSION,
        scoring_version=COVERAGE_SCORING,
        data_version=DATA_VERSION,
        evidence_stamp=CURRENT,
        pages_ok=len(inventory),
        notes=["no 'excluded' status exists: a sold item maps to a page (dedicated) or a section (merged)",
               "priority orders the calendar; it never removes a ledger row"],
        missing=[],
        signal_count=len(signals),
        signal_total=len(signals),
        signals=signals,
        findings=findings,
    )
    envelope["source"] = {"inventory": inventory_path, "ledger": ledger_path, "method": COVERAGE_SCORING}
    envelope["summary"] = {
        "items": len(inventory), "ledger_rows": len(ledger),
        "dedicated": status_counts["dedicated"], "merged": status_counts["merged"],
        "pending": pending, "unaccounted": len(unaccounted), "orphan_rows": len(orphans),
        "invalid_status": invalid, "merged_without_target": merged_without_target,
    }
    envelope["gate"] = {
        "passed": gate_passed,
        "reason": "every item maps to a page" if gate_passed
        else "unaccounted, pending or invalid rows remain",
    }
    return envelope
