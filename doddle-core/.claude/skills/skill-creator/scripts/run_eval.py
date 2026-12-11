#!/usr/bin/env python3
"""Harness-agnostic skill eval runner (trigger precision/recall + task checks).

Supports Pi (`--mode json`), OpenCode (`opencode run`), and DeepSeek Harness (`dsh`).
Stdlib only — zero external dependencies.

Usage:
  python3 scripts/run_eval.py \\
    --mode trigger \\
    --skill-dir <path-to-skill> \\
    --eval-file <path-to-trigger_evals.json> \\
    [--output-json report.json] [--dry-run]

  python3 scripts/run_eval.py \\
    --mode task \\
    --skill-dir <path-to-skill> \\
    --eval-file <path-to-task_evals.json> \\
    [--output-json task_report.json] [--dry-run]
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Dict, List, Optional

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from runners import get_runner, stage_skill_workspace


def _openai_chat(
    prompt: str,
    model: str,
    base_url: str,
    api_key: str,
    timeout_s: int = 60,
) -> str:
    url = base_url.rstrip("/") + "/chat/completions"
    payload = json.dumps(
        {
            "model": model,
            "temperature": 0.0,
            "messages": [{"role": "user", "content": prompt}],
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout_s) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    return body["choices"][0]["message"]["content"]


def _compute_trigger_metrics(records: List[Dict]) -> Dict:
    tp = sum(1 for r in records if r["should_trigger"] and r["triggered"])
    fp = sum(1 for r in records if (not r["should_trigger"]) and r["triggered"])
    fn = sum(1 for r in records if r["should_trigger"] and (not r["triggered"]))
    tn = sum(1 for r in records if (not r["should_trigger"]) and (not r["triggered"]))
    precision = tp / (tp + fp) if (tp + fp) else 1.0
    recall = tp / (tp + fn) if (tp + fn) else 1.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
    accuracy = (tp + tn) / len(records) if records else 0.0
    return {
        "total": len(records),
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "accuracy": round(accuracy, 4),
    }


def run_trigger_eval(
    skill_dir: Path,
    eval_cfg: Dict,
    timeout_s: int = 120,
    dry_run: bool = False,
) -> Dict:
    skill_name = eval_cfg.get("skill_name") or skill_dir.name
    models = eval_cfg.get("models") or [{"harness": "pi", "provider": None, "model": None}]
    cases = eval_cfg.get("cases") or []

    per_model = []
    all_records = []

    for entry in models:
        harness = entry["harness"]
        provider = entry.get("provider")
        model = entry.get("model")
        runner = get_runner(harness)
        records = []

        for case in cases:
            ws = stage_skill_workspace(skill_dir)
            try:
                res = runner(
                    workspace=ws,
                    skill_name=skill_name,
                    query=case["query"],
                    provider=provider,
                    model=model,
                    timeout_s=timeout_s,
                    dry_run=dry_run,
                )
            finally:
                shutil.rmtree(ws, ignore_errors=True)

            rec = {
                "case_id": case.get("id", ""),
                "query": case["query"],
                "should_trigger": bool(case["should_trigger"]),
                "triggered": res.triggered,
                "correct": res.triggered == bool(case["should_trigger"]),
                "exit_code": res.exit_code,
                "duration_ms": res.duration_ms,
                "error": res.error,
                "harness": harness,
                "model": res.model,
            }
            records.append(rec)
            all_records.append(rec)

        per_model.append(
            {
                "harness": harness,
                "provider": provider,
                "model": model,
                "metrics": _compute_trigger_metrics(records),
                "cases": records,
            }
        )

    return {
        "mode": "trigger",
        "skill_name": skill_name,
        "dry_run": dry_run,
        "aggregate": _compute_trigger_metrics(all_records),
        "per_model": per_model,
    }


def _run_deterministic_check(ws: Path, check: Dict) -> Dict:
    ctype = check.get("type")
    if ctype == "file_exists":
        target = ws / check["path"]
        ok = target.exists()
        return {"type": ctype, "path": check["path"], "passed": ok, "detail": "exists" if ok else "missing"}
    if ctype == "regex_match":
        target = ws / check["path"]
        if not target.exists():
            return {"type": ctype, "path": check["path"], "passed": False, "detail": "file missing"}
        text = target.read_text(encoding="utf-8", errors="replace")
        ok = bool(re.search(check["pattern"], text, re.M))
        return {"type": ctype, "path": check["path"], "passed": ok, "detail": f"pattern={check['pattern']}"}
    if ctype == "command_exit_zero":
        proc = subprocess.run(check["cmd"], shell=True, cwd=str(ws), capture_output=True, text=True)
        ok = proc.returncode == 0
        return {
            "type": ctype,
            "cmd": check["cmd"],
            "passed": ok,
            "detail": f"exit={proc.returncode}",
        }
    return {"type": str(ctype), "passed": False, "detail": f"unknown check type '{ctype}'"}


def _grade_rubric(output_text: str, rubric_checks: List[str], grader_cfg: Dict) -> List[Dict]:
    base_url = os.environ.get(grader_cfg.get("base_url_env", "OPENAI_BASE_URL"), "")
    api_key = os.environ.get(grader_cfg.get("api_key_env", "OPENAI_API_KEY"), "")
    model = grader_cfg.get("model", "deepseek-chat")
    if not base_url or not api_key:
        return [{"criterion": c, "passed": None, "detail": "skipped (grader env vars unset)"} for c in rubric_checks]

    prompt = (
        "Grade the assistant output below against each criterion. "
        "Return strict JSON array of objects: [{\"criterion\": \"...\", \"passed\": true/false, \"reason\": \"...\"}].\n\n"
        f"Criteria:\n{json.dumps(rubric_checks, indent=2)}\n\n"
        f"Output:\n{output_text[:12000]}"
    )
    try:
        raw = _openai_chat(prompt, model=model, base_url=base_url, api_key=api_key)
        m = re.search(r"\[.*\]", raw, re.S)
        parsed = json.loads(m.group(0) if m else raw)
        return parsed if isinstance(parsed, list) else []
    except Exception as exc:
        return [{"criterion": c, "passed": None, "detail": f"grader error: {exc}"} for c in rubric_checks]


def run_task_eval(
    skill_dir: Path,
    eval_cfg: Dict,
    timeout_s: int = 180,
    dry_run: bool = False,
) -> Dict:
    skill_name = eval_cfg.get("skill_name") or skill_dir.name
    models = eval_cfg.get("models") or [{"harness": "pi", "provider": None, "model": None}]
    grader_cfg = eval_cfg.get("grader") or {}
    cases = eval_cfg.get("cases") or []

    results = []
    for entry in models:
        harness = entry["harness"]
        provider = entry.get("provider")
        model = entry.get("model")
        runner = get_runner(harness)

        for case in cases:
            ws = stage_skill_workspace(skill_dir, setup_files=case.get("setup_files"))
            try:
                res = runner(
                    workspace=ws,
                    skill_name=skill_name,
                    query=case["prompt"],
                    provider=provider,
                    model=model,
                    timeout_s=timeout_s,
                    dry_run=dry_run,
                )
                det_results = (
                    [{"type": c.get("type"), "passed": None, "detail": "dry-run"} for c in case.get("deterministic_checks", [])]
                    if dry_run
                    else [_run_deterministic_check(ws, c) for c in case.get("deterministic_checks", [])]
                )
                rubric_results = (
                    [{"criterion": c, "passed": None, "detail": "dry-run"} for c in case.get("rubric_checks", [])]
                    if dry_run or not case.get("rubric_checks")
                    else _grade_rubric(res.output_text, case["rubric_checks"], grader_cfg)
                )
            finally:
                shutil.rmtree(ws, ignore_errors=True)

            det_passed = all(d["passed"] is True for d in det_results) if det_results else True
            results.append(
                {
                    "case_id": case.get("id", ""),
                    "harness": harness,
                    "model": res.model,
                    "triggered": res.triggered,
                    "exit_code": res.exit_code,
                    "duration_ms": res.duration_ms,
                    "deterministic_passed": det_passed,
                    "deterministic_checks": det_results,
                    "rubric_checks": rubric_results,
                    "error": res.error,
                }
            )

    passed_count = sum(1 for r in results if r["deterministic_passed"] and r["exit_code"] == 0)
    return {
        "mode": "task",
        "skill_name": skill_name,
        "dry_run": dry_run,
        "summary": {
            "total_runs": len(results),
            "deterministic_passed": passed_count,
            "pass_rate": round(passed_count / len(results), 4) if results else 0.0,
        },
        "runs": results,
    }


def _print_summary(report: Dict):
    if report["mode"] == "trigger":
        agg = report["aggregate"]
        print(
            f"[TRIGGER EVAL] {report['skill_name']} "
            f"(dry_run={report['dry_run']}) — "
            f"F1={agg['f1']:.2f} Precision={agg['precision']:.2f} Recall={agg['recall']:.2f} "
            f"(TP={agg['tp']} FP={agg['fp']} FN={agg['fn']} TN={agg['tn']})"
        )
        for m in report["per_model"]:
            mm = m["metrics"]
            print(
                f"  - {m['harness']}:{m['provider'] or ''}/{m['model'] or 'default'} -> "
                f"F1={mm['f1']:.2f} P={mm['precision']:.2f} R={mm['recall']:.2f}"
            )
    else:
        s = report["summary"]
        print(
            f"[TASK EVAL] {report['skill_name']} (dry_run={report['dry_run']}) — "
            f"{s['deterministic_passed']}/{s['total_runs']} passed ({s['pass_rate']*100:.1f}%)"
        )


def main():
    parser = argparse.ArgumentParser(description="Run harness-agnostic trigger or task evals for a skill.")
    parser.add_argument("--mode", choices=["trigger", "task"], required=True)
    parser.add_argument("--skill-dir", type=Path, required=True)
    parser.add_argument("--eval-file", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, default=None)
    parser.add_argument("--timeout", type=int, default=120)
    parser.add_argument("--dry-run", action="store_true", help="Stage workspaces and validate wiring without invoking CLIs")
    args = parser.parse_args()

    eval_cfg = json.loads(args.eval_file.read_text(encoding="utf-8"))
    if args.mode == "trigger":
        report = run_trigger_eval(args.skill_dir.resolve(), eval_cfg, timeout_s=args.timeout, dry_run=args.dry_run)
    else:
        report = run_task_eval(args.skill_dir.resolve(), eval_cfg, timeout_s=args.timeout, dry_run=args.dry_run)

    _print_summary(report)
    if args.output_json:
        args.output_json.parent.mkdir(parents=True, exist_ok=True)
        args.output_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(f"Wrote report: {args.output_json}")


if __name__ == "__main__":
    main()
