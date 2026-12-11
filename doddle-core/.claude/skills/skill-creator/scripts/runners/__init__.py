"""Harness-agnostic runner registry for skill evaluation (Pi, OpenCode, DeepSeek Harness)."""
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional
import shutil
import tempfile


@dataclass
class RunnerResult:
    harness: str
    model: str
    query: str
    triggered: bool
    exit_code: int
    duration_ms: int
    output_text: str = ""
    tool_calls: List[Dict] = field(default_factory=list)
    error: Optional[str] = None
    raw_stderr: str = ""


def stage_skill_workspace(skill_dir: Path, setup_files: Optional[List[Dict]] = None) -> Path:
    """Create an isolated temp project with the skill staged at .agents/skills/<name>/."""
    tmp = Path(tempfile.mkdtemp(prefix="skill-eval-"))
    # Create a minimal .git marker so harnesses resolve project root cleanly
    (tmp / ".git").mkdir()
    dest = tmp / ".agents" / "skills" / skill_dir.name
    shutil.copytree(skill_dir, dest)
    for item in setup_files or []:
        rel = item.get("path")
        content = item.get("content", "")
        if rel:
            target = tmp / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
    return tmp


def get_runner(harness: str):
    """Return the run_query callable for the requested harness."""
    key = harness.strip().lower()
    if key == "pi":
        from .pi_runner import run_query
        return run_query
    if key == "opencode":
        from .opencode_runner import run_query
        return run_query
    if key in ("dsh", "deepseek", "deepseek-harness"):
        from .dsh_runner import run_query
        return run_query
    raise ValueError(f"Unsupported harness '{harness}'. Choose from: pi, opencode, dsh")
