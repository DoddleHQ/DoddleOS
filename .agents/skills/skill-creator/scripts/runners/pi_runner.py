"""Pi coding agent runner using non-interactive JSONL event stream (--mode json)."""
import json
import os
import shutil
import subprocess
import time
from pathlib import Path
from typing import Dict, List, Optional

from . import RunnerResult


def _parse_pi_jsonl(stdout: str, skill_name: str):
    """Extract assistant text, tool calls, and whether SKILL.md was read."""
    triggered = False
    tool_calls: List[Dict] = []
    text_chunks: List[str] = []

    for line in stdout.splitlines():
        line = line.strip()
        if not line or not line.startswith("{"):
            continue
        try:
            evt = json.loads(line)
        except json.JSONDecodeError:
            continue

        # Detect tool invocations across Pi JSONL event shapes
        evt_type = str(evt.get("type", ""))
        tool_name = evt.get("toolName") or evt.get("name") or ""
        args = evt.get("args") or evt.get("input") or {}
        if isinstance(evt.get("toolCall"), dict):
            tc = evt["toolCall"]
            tool_name = tc.get("name", tool_name)
            args = tc.get("arguments", tc.get("args", args))

        if tool_name or "tool" in evt_type:
            tool_calls.append({"type": evt_type, "tool": tool_name, "args": args})
            serialized = json.dumps(args, ensure_ascii=False)
            if (
                f"{skill_name}/SKILL.md" in serialized
                or (tool_name.lower() in ("read", "read_file", "read_skill_file") and skill_name in serialized)
                or (tool_name.lower() == "skill" and skill_name in serialized)
            ):
                triggered = True

        # Collect final assistant text
        if evt_type in ("message_end", "assistant_message", "text"):
            msg = evt.get("message") or evt
            content = msg.get("content", "")
            if isinstance(content, str) and content:
                text_chunks.append(content)
            elif isinstance(content, list):
                for part in content:
                    if isinstance(part, dict) and part.get("type") == "text":
                        text_chunks.append(part.get("text", ""))

    # Fallback heuristic if raw JSONL referenced the skill file directly
    if not triggered and f".agents/skills/{skill_name}/SKILL.md" in stdout:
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
    model_label = f"{provider}/{model}" if provider and model else (model or "default")
    if dry_run:
        return RunnerResult(
            harness="pi",
            model=model_label,
            query=query,
            triggered=False,
            exit_code=0,
            duration_ms=0,
            output_text="[dry-run] skipped pi execution",
        )

    pi_bin = shutil.which("pi")
    if not pi_bin:
        return RunnerResult(
            harness="pi",
            model=model_label,
            query=query,
            triggered=False,
            exit_code=127,
            duration_ms=0,
            error="pi CLI not found in PATH. Install via https://pi.dev/",
        )

    cmd = [pi_bin, "--no-session", "--approve", "--mode", "json"]
    if provider:
        cmd += ["--provider", provider]
    if model:
        cmd += ["--model", model]
    cmd += ["-p", query]

    env = os.environ.copy()
    env.setdefault("PI_OFFLINE", "1")
    env.setdefault("PI_SKIP_VERSION_CHECK", "1")

    t0 = time.monotonic()
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(workspace),
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout_s,
        )
    except subprocess.TimeoutExpired:
        return RunnerResult(
            harness="pi",
            model=model_label,
            query=query,
            triggered=False,
            exit_code=124,
            duration_ms=int((time.monotonic() - t0) * 1000),
            error=f"pi timed out after {timeout_s}s",
        )

    duration_ms = int((time.monotonic() - t0) * 1000)
    triggered, output_text, tool_calls = _parse_pi_jsonl(proc.stdout, skill_name)
    return RunnerResult(
        harness="pi",
        model=model_label,
        query=query,
        triggered=triggered,
        exit_code=proc.returncode,
        duration_ms=duration_ms,
        output_text=output_text or proc.stdout.strip(),
        tool_calls=tool_calls,
        error=None if proc.returncode == 0 else f"pi exited with {proc.returncode}",
        raw_stderr=proc.stderr.strip(),
    )
