#!/usr/bin/env python3
"""Run the pinned unslop-anything detector and normalize its JSON output.

The upstream detector is an optional external MIT-licensed tool. This wrapper
does not vendor its code. It converts:

    {version, filesScanned, unreadable, skipped, findings: [...]}

into the ux-design findings contract validated by validate_findings.py.

Stdlib only.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Sequence

DEFAULT_PACKAGE_VERSION = "4.1.0"
SEVERITY_MAP = {
    "critical": "Critical",
    "noticeable": "High",
    "minor": "Low",
}
FAMILY_IMPACT = {
    "looks-generated": "The interface may read as a generic AI-generated template rather than this product.",
    "accessibility": "Some users may be blocked or lose context because an accessibility control or state is missing.",
    "interaction": "The interaction may feel unresponsive, ambiguous, or error-prone.",
    "forms": "Form completion or error recovery may be harder than necessary.",
    "navigation": "Users may become lost or use the wrong control because navigation does not match platform expectations.",
    "performance": "The implementation may create avoidable rendering or responsiveness cost.",
    "truthfulness": "The interface may show data, status, or claims that are not supported by the product state.",
    "platform": "Platform conventions are mismatched, which can make a mobile app feel like a web page or vice versa.",
}


def build_command(
    targets: Sequence[str],
    *,
    platform: str | None = None,
    version: str = DEFAULT_PACKAGE_VERSION,
) -> list[str]:
    command = [
        "npx",
        "--yes",
        f"unslop-anything@{version}",
        "detect",
        "--json",
        *targets,
    ]
    if platform:
        if platform not in {"web", "mobile", "universal"}:
            raise ValueError("platform must be web, mobile, or universal")
        command.extend(["--platform", platform])
    return command


def extract_json(stdout: str) -> dict[str, Any]:
    text = stdout.strip()
    if not text:
        raise ValueError("detector produced no JSON output")
    try:
        data = json.loads(text)
        if isinstance(data, dict):
            return data
    except json.JSONDecodeError:
        pass

    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end <= start:
        raise ValueError("could not locate a JSON object in detector output")
    data = json.loads(text[start : end + 1])
    if not isinstance(data, dict):
        raise ValueError("detector JSON was not an object")
    return data


def slugify(value: str) -> str:
    value = re.sub(r"[^A-Za-z0-9._-]+", "-", value).strip("-")
    return value[:80] or "item"


def normalize_finding(raw: dict[str, Any], index: int) -> dict[str, Any]:
    rule = str(raw.get("rule") or raw.get("ruleId") or "unknown-rule")
    family = str(raw.get("family") or "general")
    severity_raw = str(raw.get("severity") or "minor").lower()
    severity = SEVERITY_MAP.get(severity_raw, "Medium")
    file_path = str(raw.get("file") or raw.get("filePath") or "unknown-file")
    line = raw.get("line") or raw.get("lineNumber") or 1
    message = str(raw.get("message") or "Detector reported a UI issue.")
    fix = str(raw.get("fix") or "Inspect the flagged code in context; remove the pattern, use a native element/token, or document a waiver.")
    snippet = str(raw.get("snippet") or "").strip()

    location = f"{file_path}:{line}"
    evidence = location + (f"\n{snippet}" if snippet else "")
    finding_id = f"UX-SCAN-{slugify(rule)}-{slugify(file_path)}-L{line}"
    impact = FAMILY_IMPACT.get(
        family,
        "A user task may be slower, less clear, less accessible, or less native to the platform.",
    )

    return {
        "id": finding_id,
        "severity": severity,
        "evidence_class": "deterministic",
        "surface": file_path,
        "observation": f"[unslop:{rule}] {message}",
        "user_impact": impact,
        "principle": f"AI-slop/platform-native UI review ({family})",
        "fix": fix,
        "evidence": evidence,
        "verification": (
            "Open the cited location and confirm the pattern is rendered. Check the running UI, "
            "keyboard/focus behavior, viewport/text scaling, and whether a documented brand or "
            "platform waiver applies. Re-run the detector after the fix."
        ),
        "effort": "S",
        "source": {
            "tool": "unslop-anything",
            "rule": rule,
            "family": family,
            "raw_severity": severity_raw,
        },
    }


def normalize_result(raw: dict[str, Any], command: Sequence[str]) -> dict[str, Any]:
    raw_findings = raw.get("findings")
    if not isinstance(raw_findings, list):
        raw_findings = []
    findings = [
        normalize_finding(item, index)
        for index, item in enumerate(raw_findings, start=1)
        if isinstance(item, dict)
    ]
    return {
        "schema": "doddle.ux.findings/v1",
        "source": {
            "tool": "unslop-anything",
            "command": list(command),
            "detector_version": raw.get("version"),
            "files_scanned": raw.get("filesScanned"),
            "unreadable": raw.get("unreadable", []),
            "skipped": raw.get("skipped", []),
            "detector_message": raw.get("message"),
        },
        "findings": findings,
    }


def run_detect(command: Sequence[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, capture_output=True, text=True, check=False)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("targets", nargs="*", default=["."], help="Source paths to scan")
    parser.add_argument("--platform", choices=["web", "mobile", "universal"], default=None)
    parser.add_argument("--version", default=DEFAULT_PACKAGE_VERSION)
    parser.add_argument("--out", default="ux-detect-findings.json")
    parser.add_argument("--raw-out", default=None)
    parser.add_argument("--no-run", action="store_true", help="Print the command and exit")
    args = parser.parse_args(argv)

    try:
        command = build_command(args.targets, platform=args.platform, version=args.version)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    if args.no_run:
        print(" ".join(command))
        return 0

    try:
        completed = run_detect(command)
    except FileNotFoundError:
        print(
            "ERROR: npx/Node was not found. Install Node 18+ or run the manual ai-slop review.",
            file=sys.stderr,
        )
        return 1

    # Upstream exits 2 when findings are present. That is still a successful scan.
    if completed.returncode not in (0, 2):
        detail = (completed.stderr or completed.stdout or "").strip()
        print(f"ERROR: detector failed with exit {completed.returncode}\n{detail}", file=sys.stderr)
        return 1

    try:
        raw = extract_json(completed.stdout)
    except (json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        if completed.stderr.strip():
            print(completed.stderr.strip(), file=sys.stderr)
        return 1

    if args.raw_out:
        Path(args.raw_out).write_text(json.dumps(raw, indent=2) + "\n", encoding="utf-8")

    normalized = normalize_result(raw, command)
    out_path = Path(args.out)
    out_path.write_text(json.dumps(normalized, indent=2) + "\n", encoding="utf-8")

    count = len(normalized["findings"])
    print(f"Normalized {count} detector finding(s) -> {out_path}")
    if raw.get("unreadable"):
        print(f"WARNING: {len(raw['unreadable'])} unreadable file(s); scan is incomplete.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
