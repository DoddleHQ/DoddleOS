#!/usr/bin/env python3
"""Validate a ux-design findings JSON document.

Usage:
    python3 validate_findings.py findings.json

The expected document is either:
    [ { ...finding... }, ... ]
or:
    { "findings": [ { ...finding... }, ... ] }

Stdlib only. Exits 1 when the document cannot be read or contains schema errors.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

SEVERITIES = {"Blocker", "Critical", "High", "Medium", "Low", "Nit"}
EVIDENCE_CLASSES = {
    "observed",
    "code-inspection",
    "deterministic",
    "user-supplied",
    "advisory",
    "NOT AVAILABLE",
}
REQUIRED_FIELDS = (
    "id",
    "severity",
    "evidence_class",
    "observation",
    "user_impact",
    "principle",
    "fix",
    "evidence",
    "verification",
)


def load_findings(path: Path) -> list[dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, list):
        findings = data
    elif isinstance(data, dict) and isinstance(data.get("findings"), list):
        findings = data["findings"]
    else:
        raise ValueError("document must be a finding list or an object with a findings list")
    if not all(isinstance(item, dict) for item in findings):
        raise ValueError("every finding must be an object")
    return findings


def validate(findings: list[dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    seen_ids: set[str] = set()

    if not findings:
        errors.append("findings list is empty; use an explicit no-issue report if appropriate")

    for index, finding in enumerate(findings, start=1):
        label = finding.get("id") or f"finding[{index}]"

        for field in REQUIRED_FIELDS:
            value = finding.get(field)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{label}: missing or empty required field '{field}'")

        finding_id = finding.get("id")
        if isinstance(finding_id, str) and finding_id.strip():
            if finding_id in seen_ids:
                errors.append(f"{label}: duplicate finding id")
            seen_ids.add(finding_id)

        severity = finding.get("severity")
        if isinstance(severity, str) and severity not in SEVERITIES:
            errors.append(
                f"{label}: invalid severity '{severity}' "
                f"(expected one of {sorted(SEVERITIES)})"
            )

        evidence_class = finding.get("evidence_class")
        if isinstance(evidence_class, str) and evidence_class not in EVIDENCE_CLASSES:
            errors.append(
                f"{label}: invalid evidence_class '{evidence_class}' "
                f"(expected one of {sorted(EVIDENCE_CLASSES)})"
            )

        effort = finding.get("effort")
        if effort is not None and effort not in {"S", "M", "L"}:
            errors.append(f"{label}: effort must be S, M, or L when present")

    return errors


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Usage: python3 validate_findings.py <findings.json>", file=sys.stderr)
        return 2

    path = Path(argv[1])
    if not path.exists():
        print(f"ERROR: file not found: {path}", file=sys.stderr)
        return 1

    try:
        findings = load_findings(path)
        errors = validate(findings)
    except (json.JSONDecodeError, ValueError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    counts = Counter(str(f.get("severity", "Invalid")) for f in findings)
    print(f"Validated {len(findings)} finding(s): {dict(sorted(counts.items()))}")

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        print(f"\nFAIL: {len(errors)} schema error(s)", file=sys.stderr)
        return 1

    print("PASS: findings contract valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
