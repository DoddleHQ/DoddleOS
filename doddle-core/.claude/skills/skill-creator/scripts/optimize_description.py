#!/usr/bin/env python3
"""OpenAI-compatible iterative description optimizer for Agent Skills.

Replaces Anthropic's Claude-only run_loop.py + improve_description.py with a
harness-agnostic loop that works with Pi, OpenCode, and DeepSeek Harness and
any OpenAI-compatible LLM endpoint (DeepSeek, OpenRouter, vLLM, Ollama, etc.).

Stdlib only — zero external dependencies.

Usage:
  OPENAI_BASE_URL=https://api.deepseek.com/v1 \\
  OPENAI_API_KEY=... \\
  python3 scripts/optimize_description.py \\
    --skill-dir <path-to-skill> \\
    --eval-file <path-to-trigger_evals.json> \\
    --optimizer-model deepseek-chat \\
    --max-iterations 3 \\
    [--apply] [--dry-run]
"""
import argparse
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Dict, List

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from run_eval import _openai_chat, run_trigger_eval
from validate_skill import parse_frontmatter, validate

DESC_LINE_RE = re.compile(r"(^description:\s*)(.+)$", re.M)


def _replace_description(skill_md_text: str, new_desc: str) -> str:
    clean = " ".join(new_desc.strip().splitlines()).strip()
    if ":" in clean and not (clean.startswith('"') and clean.endswith('"')):
        safe = '"' + clean.replace('"', '\\"') + '"'
    else:
        safe = clean
    if not DESC_LINE_RE.search(skill_md_text):
        raise ValueError("Could not locate single-line 'description:' field in SKILL.md frontmatter")
    return DESC_LINE_RE.sub(lambda m: f"{m.group(1)}{safe}", skill_md_text, count=1)


def _propose_description(
    current_desc: str,
    report: Dict,
    optimizer_model: str,
    base_url: str,
    api_key: str,
) -> str:
    fps: List[str] = []
    fns: List[str] = []
    for m in report.get("per_model", []):
        for c in m.get("cases", []):
            if c["should_trigger"] and not c["triggered"]:
                fns.append(f"[{m['harness']}:{m['model']}] {c['query']}")
            elif (not c["should_trigger"]) and c["triggered"]:
                fps.append(f"[{m['harness']}:{m['model']}] {c['query']}")

    prompt = f"""You optimize Agent Skill YAML `description` strings for open-source LLMs (DeepSeek, Qwen, GLM, Llama).

Current description:
{current_desc}

Current trigger metrics:
{json.dumps(report["aggregate"], indent=2)}

False negatives (SHOULD have triggered, did NOT):
{json.dumps(fns[:15], indent=2)}

False positives (should NOT have triggered, DID trigger):
{json.dumps(fps[:15], indent=2)}

Rules:
1. Return ONLY the single-line improved description text (no markdown fences, no YAML key prefix, no explanation).
2. Stay between 180 and 600 characters (hard max 1024).
3. Include an explicit "Use when ..." clause covering the missed positive intents.
4. Include an explicit "Do NOT use when ..." clause excluding the false-positive intents.
5. Keep wording concrete and free of fluff.
"""
    raw = _openai_chat(prompt, model=optimizer_model, base_url=base_url, api_key=api_key)
    cleaned = raw.strip().strip("`").strip()
    cleaned = re.sub(r"^description:\s*", "", cleaned, flags=re.I).strip()
    return " ".join(cleaned.splitlines())[:1024]


def main():
    parser = argparse.ArgumentParser(description="Optimize a skill's YAML description using trigger evals.")
    parser.add_argument("--skill-dir", type=Path, required=True)
    parser.add_argument("--eval-file", type=Path, required=True)
    parser.add_argument("--optimizer-model", default="deepseek-chat")
    parser.add_argument("--base-url-env", default="OPENAI_BASE_URL")
    parser.add_argument("--api-key-env", default="OPENAI_API_KEY")
    parser.add_argument("--max-iterations", type=int, default=3)
    parser.add_argument("--target-f1", type=float, default=0.95)
    parser.add_argument("--timeout", type=int, default=120)
    parser.add_argument("--apply", action="store_true", help="Write the best description back to SKILL.md")
    parser.add_argument("--output-json", type=Path, default=None)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    skill_dir = args.skill_dir.resolve()
    skill_md = skill_dir / "SKILL.md"
    orig_text = skill_md.read_text(encoding="utf-8")
    fm, _ = parse_frontmatter(orig_text)
    if not fm or not fm.get("description"):
        sys.exit("ERR: SKILL.md is missing frontmatter description")

    eval_cfg = json.loads(args.eval_file.read_text(encoding="utf-8"))
    base_url = os.environ.get(args.base_url_env, "")
    api_key = os.environ.get(args.api_key_env, "")

    if not args.dry_run and (not base_url or not api_key):
        sys.exit(f"ERR: Set {args.base_url_env} and {args.api_key_env} before running optimizer (or use --dry-run).")

    current_desc = fm["description"]
    best_desc = current_desc
    best_f1 = -1.0
    history = []

    for it in range(1, args.max_iterations + 1):
        tmp_root = Path(tempfile.mkdtemp(prefix="skill-opt-"))
        cand_dir = tmp_root / skill_dir.name
        shutil.copytree(skill_dir, cand_dir)
        try:
            cand_text = _replace_description(orig_text, current_desc)
            (cand_dir / "SKILL.md").write_text(cand_text, encoding="utf-8")
            errs, warns = validate(cand_dir)
            report = run_trigger_eval(cand_dir, eval_cfg, timeout_s=args.timeout, dry_run=args.dry_run)
        finally:
            shutil.rmtree(tmp_root, ignore_errors=True)

        f1 = report["aggregate"]["f1"]
        history.append(
            {
                "iteration": it,
                "description": current_desc,
                "validation_errors": errs,
                "validation_warnings": warns,
                "aggregate": report["aggregate"],
            }
        )
        print(f"[Iter {it}] F1={f1:.3f} (P={report['aggregate']['precision']:.2f} R={report['aggregate']['recall']:.2f}) errs={len(errs)}")

        if not errs and f1 > best_f1:
            best_f1 = f1
            best_desc = current_desc

        if args.dry_run or f1 >= args.target_f1 or it == args.max_iterations:
            break

        current_desc = _propose_description(current_desc, report, args.optimizer_model, base_url, api_key)

    result = {
        "skill_dir": str(skill_dir),
        "best_f1": best_f1,
        "best_description": best_desc,
        "applied": False,
        "iterations": history,
    }

    if args.apply and best_desc != fm["description"] and not args.dry_run:
        updated = _replace_description(orig_text, best_desc)
        skill_md.write_text(updated, encoding="utf-8")
        result["applied"] = True
        print(f"Applied best description (F1={best_f1:.3f}) to {skill_md}")
    else:
        print(f"Best description (F1={best_f1:.3f}):\n  {best_desc}")

    if args.output_json:
        args.output_json.parent.mkdir(parents=True, exist_ok=True)
        args.output_json.write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(f"Wrote optimization log: {args.output_json}")


if __name__ == "__main__":
    main()
