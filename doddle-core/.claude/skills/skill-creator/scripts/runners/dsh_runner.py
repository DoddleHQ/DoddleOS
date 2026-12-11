"""DeepSeek Harness (dsh) runner adapter.

Stages the skill under .agents/skills/<skill-name>/SKILL.md (discovered by
@deepseek-ai/dsh-skill-filesystem at rank 200) and invokes the configured DSH
headless CLI command. Override the base command with DSH_EVAL_CMD if running
from a local clone or custom wrapper (default: `dsh run`).
"""
import json
import os
import re
import shlex
import shutil
import subprocess
import time
from pathlib import Path
from typing import Dict, List, Optional

from . import RunnerResult


def _detect_dsh_trigger(stdout: str, stderr: str, skill_name: str):
    """Detect DeepSeek Harness `tool-skill` / SKILL.md activation from traces."""
    combined = f"{stdout}\n{stderr}"
    tool_calls: List[Dict] = []
    triggered = False

    for line in stdout.splitlines():
        s = line.strip()
        if s.startswith("{"):
            try:
                evt = json.loads(s)
            except json.JSONDecodeError:
                continue
            serialized = json.dumps(evt, ensure_ascii=False)
            if "skill" in serialized.lower() and skill_name in serialized:
                tool_calls.append(evt)
                triggered = True

    patterns = [
        rf"Load skill\s+{re.escape(skill_name)}\b",
        rf"tool-skill[^\n]*{re.escape(skill_name)}",
        rf"\.agents/skills/{re.escape(skill_name)}/SKILL\.md",
    ]
    if not triggered and any(re.search(p, combined, re.I) for p in patterns):
        triggered = True

    return triggered, stdout.strip(), tool_calls


def run_query(
    workspace: Path,
    skill_name: str,
    query: str,
    provider: Optional[str] = None,
    model: Optional[str] = None,
    timeout_s: int = 120,
    dry_run: bool = False,
) -> RunnerResult:
    model_label = f"{provider}/{model}" if provider and model else (model or "deepseek-default")

    if dry_run:
        return RunnerResult(
            harness="dsh",
            model=model_label,
            query=query,
            triggered=False,
            exit_code=0,
            duration_ms=0,
            output_text="[dry-run] skipped DeepSeek Harness execution",
        )

    custom_cmd = os.environ.get("DSH_EVAL_CMD")
    if custom_cmd:
        cmd = shlex.split(custom_cmd)
    else:
        dsh_bin = shutil.which("dsh")
        if not dsh_bin:
            return RunnerResult(
                harness="dsh",
                model=model_label,
                query=query,
                triggered=False,
                exit_code=127,
                duration_ms=0,
                error="dsh CLI not found in PATH. Install @deepseek-ai/dsh or set DSH_EVAL_CMD.",
            )
        cmd = [dsh_bin, "run"]

    if model:
        cmd += ["--model", model]
    cmd.append(query)

    t0 = time.monotonic()
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(workspace),
            env=os.environ.copy(),
            capture_output=True,
            text=True,
            timeout=timeout_s,
        )
    except subprocess.TimeoutExpired:
        return RunnerResult(
            harness="dsh",
            model=model_label,
            query=query,
            triggered=False,
            exit_code=124,
            duration_ms=int((time.monotonic() - t0) * 1000),
            error=f"dsh timed out after {timeout_s}s",
        )

    duration_ms = int((time.monotonic() - t0) * 1000)
    triggered, output_text, tool_calls = _detect_dsh_trigger(proc.stdout, proc.stderr, skill_name)
    return RunnerResult(
        harness="dsh",
        model=model_label,
        query=query,
        triggered=triggered,
        exit_code=proc.returncode,
        duration_ms=duration_ms,
        output_text=output_text,
        tool_calls=tool_calls,
        error=None if proc.returncode == 0 else f"dsh exited with {proc.returncode}",
        raw_stderr=proc.stderr.strip(),
    )
