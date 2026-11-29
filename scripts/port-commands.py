#!/usr/bin/env python3
"""Port the Claude Code slash commands to opencode and Gemini CLI.

Source of truth:  .claude/commands/<group>/<name>.md   (Claude Code)
Generated:
  opencode       .opencode/commands/<group>/<name>.md    (/group/name, $ARGUMENTS)
  Gemini CLI     .gemini/commands/<group>/<name>.toml    (/group:name, {{args}})

Run:  python3 scripts/port-commands.py          # write
      python3 scripts/port-commands.py --check  # fail if the tree is stale (CI)
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / ".claude" / "commands"
OPENCODE_OUT = ROOT / ".opencode" / "commands"
GEMINI_OUT = ROOT / ".gemini" / "commands"
GROUPS = ("seo", "geo")

FM_RE = re.compile(r"^---\n(.*?)\n---\n?", re.S)


def parse_frontmatter(text: str) -> Tuple[Dict[str, str], str]:
    match = FM_RE.match(text)
    if not match:
        return {}, text
    meta: Dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip()
    return meta, text[match.end():]


def toml_escape(body: str) -> str:
    """Escape a body for a TOML multi-line basic string."""
    body = body.replace("\\", "\\\\")
    body = body.replace('"""', '\\"\\"\\"')
    return body.rstrip() + "\n"


def build_body(meta: Dict[str, str], body: str, args_placeholder: str) -> str:
    """Shared body: Claude Code content + an explicit argument line."""
    hint = meta.get("argument-hint", "").strip().strip("[]").strip()
    parts = [body.strip()]
    if hint:
        parts.append(f"Expected arguments: {hint}")
    parts.append(f"Arguments supplied: {args_placeholder}")
    return "\n\n".join(parts) + "\n"


def render_opencode(meta: Dict[str, str], body: str) -> str:
    description = meta.get("description", "DoddleOS command")
    fm = "---\ndescription: " + description + "\n---\n\n"
    return fm + build_body(meta, body, "$ARGUMENTS")


def render_gemini(meta: Dict[str, str], body: str) -> str:
    description = meta.get("description", "DoddleOS command")
    prompt = toml_escape(build_body(meta, body, "{{args}}"))
    return f'description = "{description}"\n\nprompt = """\n{prompt}"""\n'


def collect() -> List[Tuple[Path, Dict[str, str], str]]:
    found = []
    for group in GROUPS:
        folder = SOURCE / group
        if not folder.is_dir():
            continue
        for cmd in sorted(folder.glob("*.md")):
            meta, body = parse_frontmatter(cmd.read_text(encoding="utf-8"))
            found.append((cmd, meta, body))
    return found


def main() -> int:
    check_only = "--check" in sys.argv
    commands = collect()
    if not commands:
        print("no source commands found", file=sys.stderr)
        return 1

    stale: List[str] = []
    for cmd, meta, body in commands:
        group = cmd.parent.name
        name = cmd.stem
        targets = {
            OPENCODE_OUT / group / f"{name}.md": render_opencode(meta, body),
            GEMINI_OUT / group / f"{name}.toml": render_gemini(meta, body),
        }
        for target, content in targets.items():
            if check_only:
                current = target.read_text(encoding="utf-8") if target.exists() else None
                if current != content:
                    stale.append(str(target.relative_to(ROOT)))
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
            print(f"wrote {target.relative_to(ROOT)}")

    # Remove ports whose source command is gone.
    for out_dir in (OPENCODE_OUT, GEMINI_OUT):
        if not out_dir.exists():
            continue
        for group_dir in out_dir.iterdir():
            if not group_dir.is_dir():
                continue
            suffix = "*.toml" if out_dir == GEMINI_OUT else "*.md"
            for stale_file in group_dir.glob(suffix):
                source = SOURCE / group_dir.name / f"{stale_file.stem}.md"
                if not source.exists() and not check_only:
                    stale_file.unlink()
                    print(f"removed {stale_file.relative_to(ROOT)}")

    if check_only:
        if stale:
            print("stale command ports (run python3 scripts/port-commands.py):", file=sys.stderr)
            for path in stale:
                print(f"  {path}", file=sys.stderr)
            return 1
        print(f"command ports up to date ({len(commands)} commands)")
        return 0

    print(f"ported {len(commands)} commands to opencode + Gemini CLI")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
