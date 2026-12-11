"""OpenCode CLI headless runner adapter (`opencode run`)."""
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path
from typing import Dict, List, Optional

from . import RunnerResult


def _detect_opencode_trigger(stdout: str, stderr: str, skill_name: str):
    """Detect skill activation from OpenCode JSON events or CLI trace logs."""
    combined = f"{stdout}\n{stderr}"
    tool_calls: List[Dict] = []
    text_chunks: List[str] = []
    triggered = False

    for line in stdout.splitlines():
        s = line.strip()
        if s.startswith("{"):
            try:
                evt = json.loads(s)
            except json.JSONDecodeError:
                text_chunks.append(line)
                continue
            serialized = json.dumps(evt, ensure_ascii=False)
            if evt.get("type") in ("tool_use", "tool_call", "tool"):
                tool_calls.append(evt)
                if skill_name in serialized and ("skill" in serialized.lower() or "SKILL.md" in serialized):
                    triggered = True
            elif isinstance(evt.get("text"), str):
                text_chunks.append(evt["text"])
        else:
            text_chunks.append(line)

    # Fallback text trace patterns emitted by OpenCode CLI
    patterns = [
        rf'skill[^\n]*["\']{re.escape(skill_name)}["\']',
        rf"\.agents/skills/{re.escape(skill_name)}/SKILL\.md",
        rf"Loaded skill[:\s]+{re.escape(skill_name)}\b",
    ]
    if not triggered and any(re.search(p, combined, re.I) for p in patterns):
        triggered = True

    return triggered, "\n".join(text_chunks).strip(), tool_calls


def run_query(
    workspace: Path,
    skill_name: str,
    query: str,
    provider: Optional[str] = None,
    model: Optional[str] = None,
    timeout_s: int = 120,
    dry_run: bool = False,
) -> RunnerResult:
    full_model = f"{provider}/{model}" if (provider and model and "/" not in model) else (model or "")
    model_label = full_model or "default"

    if dry_run:
        return RunnerResult(
            harness="opencode",
            model=model_label,
            query=query,
            triggered=False,
            exit_code=0,
            duration_ms=0,
            output_text="[dry-run] skipped opencode execution",
        )

    oc_bin = shutil.which("opencode")
    if not oc_bin:
        return RunnerResult(
            harness="opencode",
            model=model_label,
            query=query,
            triggered=False,
            exit_code=127,
            duration_ms=0,
            error="opencode CLI not found in PATH.",
        )

    cmd = [oc_bin, "run"]
    if full_model:
        cmd += ["--model", full_model]
    if os.environ.get("OPENCODE_EVAL_FORMAT"):
        cmd += ["--format", os.environ["OPENCODE_EVAL_FORMAT"]]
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
            harness="opencode",
            model=model_label,
            query=query,
            triggered=False,
            exit_code=124,
            duration_ms=int((time.monotonic() - t0) * 1000),
            error=f"opencode timed out after {timeout_s}s",
        )

    duration_ms = int((time.monotonic() - t0) * 1000)
    triggered, output_text, tool_calls = _detect_opencode_trigger(proc.stdout, proc.stderr, skill_name)
    return RunnerResult(
        harness="opencode",
        model=model_label,
        query=query,
        triggered=triggered,
        exit_code=proc.returncode,
        duration_ms=duration_ms,
        output_text=output_text,
        tool_calls=tool_calls,
        error=None if proc.returncode == 0 else f"opencode exited with {proc.returncode}",
        raw_stderr=proc.stderr.strip(),
    )
