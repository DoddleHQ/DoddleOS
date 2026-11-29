#!/usr/bin/env python3
"""Check relative links and heading anchors across the repo's markdown.

Usage: python3 scripts/check-links.py [--quiet]

Only checks what this repo owns:
  - relative file links (a path that must exist on disk)
  - heading anchors within the same file (GitHub slug rules)
External URLs (http/https/mailto) are skipped - they are checked by the CI
markdown-link-check job, which is allowed to fail on network flakiness.

Code fences and inline code spans are stripped first, so example paths inside
a template or a snippet are never mistaken for links.

Stdlib only. Exit 1 if anything is broken.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", "node_modules", "dist", ".next", "build", "__pycache__"}
LINK_RE = re.compile(r"\[([^\]\n]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
HEADING_RE = re.compile(r"^#{1,6}\s+(.*)$", re.M)
FENCE_RE = re.compile(r"```.*?```", re.S)
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")


def github_slug(heading: str) -> str:
    """Match github-slugger: lowercase, drop non [\\w- ], each space -> one hyphen."""
    s = heading.strip().lower()
    s = re.sub(r"[^\w\- ]+", "", s)
    return s.replace(" ", "-")


def strip_code(text: str) -> str:
    text = FENCE_RE.sub(lambda m: "\n" * m.group(0).count("\n"), text)
    return INLINE_CODE_RE.sub("", text)


def markdown_files() -> list[Path]:
    out = []
    for p in ROOT.rglob("*.md"):
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        out.append(p)
    return sorted(out)


def main() -> int:
    quiet = "--quiet" in sys.argv
    files = markdown_files()
    broken: list[str] = []

    for f in files:
        text = strip_code(f.read_text(encoding="utf-8", errors="replace"))
        headings = {github_slug(m.group(1)) for m in HEADING_RE.finditer(text)}
        for m in LINK_RE.finditer(text):
            target = m.group(2)
            if target.startswith(("http://", "https://", "mailto:", "#!")):
                continue
            if target.startswith("#"):
                anchor = target[1:]
                if anchor and anchor not in headings:
                    broken.append(f"{f.relative_to(ROOT)}: {target} (no such heading)")
                continue
            path, _, anchor = target.partition("#")
            if not path:
                continue
            if path.startswith("/"):
                continue  # absolute site paths are not repo links
            resolved = (f.parent / path).resolve()
            if not resolved.exists():
                broken.append(f"{f.relative_to(ROOT)}: {target} (missing file)")
                continue
            if anchor and resolved.suffix.lower() == ".md":
                target_text = strip_code(resolved.read_text(encoding="utf-8", errors="replace"))
                target_heads = {github_slug(m.group(1)) for m in HEADING_RE.finditer(target_text)}
                if anchor not in target_heads:
                    broken.append(f"{f.relative_to(ROOT)}: {target} (no such heading)")

    for b in broken:
        print(f"BROKEN {b}")
    if not quiet or broken:
        print(f"\n{len(files)} markdown files checked, {len(broken)} broken link(s)/anchor(s)")
    return 1 if broken else 0


if __name__ == "__main__":
    raise SystemExit(main())
