#!/usr/bin/env python3
"""Deterministic validator for Agent Skills (OS-LLM & Cross-Harness + DoddleOS v2).

Validates a single skill directory against:
1. Agent Skills open specification (agentskills.io):
   - Exact SKILL.md casing
   - YAML frontmatter with required `name` and `description`
   - `name` matches parent folder, 1-64 chars, kebab-case (`^[a-z0-9]+(-[a-z0-9]+)*$`)
   - `description` 1-1024 chars
2. Cross-harness & OS-LLM hygiene (OpenCode, Pi, DeepSeek Harness):
   - Line budget: warns >300 lines (OS-LLM drift threshold), errors >500 lines
   - Trigger quality: warns if description lacks explicit positive/negative boundaries
   - DeepSeek Harness strict boolean check on invocation policy fields
   - Relative markdown/code file references (`scripts/`, `references/`, `assets/`) exist
   - Warns on Claude-only assumptions (`claude -p`, `.claude/commands/`) in portable skills
3. DoddleOS v2 pack skill checks (auto-enabled when `blueprint:` is in frontmatter or `--doddle` is passed):
   - Frontmatter has `id`, `version`, `blueprint`
   - `blueprint.yaml` exists, has required keys, and `id` matches frontmatter

Usage:
  python3 scripts/validate_skill.py <path-to-skill-dir> [--strict] [--doddle] [--allow-long]

Stdlib only (no external packages required).
"""
import argparse
import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
FM_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)", re.S)
LINK_RE = re.compile(r"(?:\]\(|`)((?:scripts|references|assets)/[A-Za-z0-9_./-]+)(?:\)|`)")
DSH_BOOLS = {"true", "false", "yes", "no", "on", "off", "1", "0"}
TOOL_RE = re.compile(r"doddle\.tool\.(?:v1\.[\w-]+\.[\w-]+|cli\.[\w-]+)")


def parse_frontmatter(text: str):
    """Minimal stdlib YAML frontmatter parser (handles single-line & folded scalars)."""
    m = FM_RE.match(text)
    if not m:
        return None, ""
    raw = m.group(1)
    body = text[m.end():]
    data = {}
    current_key = None
    for line in raw.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if re.match(r"^[ \t]+", line) and current_key is not None:
            # Continuation or nested block
            data[current_key] = (data[current_key] + " " + line.strip()).strip()
            continue
        if ":" in line:
            k, v = line.split(":", 1)
            k = k.strip()
            v = v.strip()
            if (len(v) >= 2) and ((v[0] == v[-1] == '"') or (v[0] == v[-1] == "'")):
                v = v[1:-1]
            data[k] = v
            current_key = k
    return data, body


def check_exact_skill_md(skill_dir: Path, errors: list):
    entries = {p.name for p in skill_dir.iterdir()}
    if "SKILL.md" in entries:
        return skill_dir / "SKILL.md"
    for name in entries:
        if name.lower() == "skill.md":
            errors.append(f"Case mismatch: found '{name}' instead of exact 'SKILL.md'")
            return skill_dir / name
    errors.append(f"Missing required SKILL.md in {skill_dir}")
    return None


def check_dsh_booleans(raw_fm: str, errors: list):
    """DeepSeek Harness drops the entire skill if invocation booleans are invalid."""
    for key in ("user-invocable", "disable-model-invocation", "model-invocable"):
        m = re.search(rf"^{key}:\s*(\S+)", raw_fm, re.M)
        if m:
            val = m.group(1).strip().strip('"').strip("'").lower()
            if val not in DSH_BOOLS:
                errors.append(
                    f"Invalid boolean '{m.group(1)}' for '{key}' "
                    "(DeepSeek Harness requires true/false/yes/no/on/off/1/0)"
                )


def check_doddle_v2(skill_dir: Path, fm: dict, errors: list, warnings: list):
    for req in ("id", "version", "blueprint"):
        if not fm.get(req):
            errors.append(f"DoddleOS v2 skill missing required frontmatter field '{req}'")
    bp_rel = fm.get("blueprint", "./blueprint.yaml").lstrip("./")
    bp_path = skill_dir / bp_rel
    if not bp_path.exists():
        errors.append(f"Missing blueprint file: {bp_path}")
        return
    bp = bp_path.read_text(encoding="utf-8")
    for key in ("id:", "version:", "kind: skill", "engine:", "inputs:", "outputs:", "nodes:"):
        if key not in bp:
            errors.append(f"{bp_path.name}: missing required key '{key}'")
    m = re.search(r"^id:\s*(\S+)", bp, re.M)
    if m and fm.get("id") and m.group(1) != fm["id"]:
        errors.append(f"ID mismatch: SKILL.md id '{fm['id']}' != {bp_path.name} id '{m.group(1)}'")
    if "doddle.tool" in bp and not TOOL_RE.search(bp):
        errors.append(f"{bp_path.name}: tool IDs must use doddle.tool.v1.<server>.<tool> or doddle.tool.cli.<cli>")


def validate(skill_dir: Path, doddle_mode: bool = False, allow_long: bool = False):
    errors, warnings = [], []

    if not skill_dir.exists() or not skill_dir.is_dir():
        return [f"Skill directory does not exist: {skill_dir}"], []

    skill_md = check_exact_skill_md(skill_dir, errors)
    if not skill_md or not skill_md.exists():
        return errors, warnings

    text = skill_md.read_text(encoding="utf-8")
    lines = text.splitlines()

    fm_match = FM_RE.match(text)
    if not fm_match:
        errors.append("SKILL.md must start with valid YAML frontmatter delimited by ---")
        return errors, warnings

    fm, body = parse_frontmatter(text)
    raw_fm = fm_match.group(1)

    # 1. Spec: name
    name = fm.get("name", "")
    if not name:
        errors.append("Frontmatter missing required field 'name'")
    else:
        if len(name) > 64:
            errors.append(f"Frontmatter 'name' exceeds 64 chars ({len(name)})")
        if not NAME_RE.match(name):
            errors.append(
                f"Frontmatter 'name' ('{name}') must be lowercase alphanumeric with single hyphens only"
            )
        if name != skill_dir.name:
            errors.append(f"Frontmatter 'name' ('{name}') must match directory name ('{skill_dir.name}')")

    # 2. Spec: description
    desc = fm.get("description", "")
    if not desc:
        errors.append("Frontmatter missing required field 'description'")
    else:
        if len(desc) > 1024:
            errors.append(f"Frontmatter 'description' exceeds 1024 chars ({len(desc)})")
        if len(desc) < 40:
            warnings.append("Description is very short (<40 chars); OS models may under-trigger")
        low = desc.lower()
        if "use when" not in low and "when the user" not in low:
            warnings.append("Description lacks explicit positive trigger ('Use when ...')")
        if "do not use" not in low and "don't use" not in low and "not for" not in low:
            warnings.append("Description lacks negative trigger boundary ('Do NOT use when ...')")

    # 3. Line budget (OS-LLM drift guard)
    line_count = len(lines)
    if line_count > 500 and not allow_long:
        errors.append(f"SKILL.md is {line_count} lines (exceeds 500-line spec cap; split into references/)")
    elif line_count > 300:
        warnings.append(f"SKILL.md is {line_count} lines (>300 lines increases OS-LLM instruction drift)")

    # 4. DeepSeek Harness boolean checks
    check_dsh_booleans(raw_fm, errors)

    # 5. Relative bundled file references
    for rel_ref in sorted(set(LINK_RE.findall(body))):
        if "*" in rel_ref or "<" in rel_ref or "..." in rel_ref or rel_ref.endswith("/"):
            continue
        target = skill_dir / rel_ref
        if not target.exists():
            errors.append(f"Referenced bundled file does not exist: {rel_ref}")

    # 6. Portable vs DoddleOS v2 mode
    is_doddle = doddle_mode or ("blueprint" in fm)
    if is_doddle:
        check_doddle_v2(skill_dir, fm, errors, warnings)
    else:
        for bad in (".claude/commands/", "ANTHROPIC_API_KEY"):
            if bad in body:
                warnings.append(f"Portable skill references Claude-specific token '{bad}'")

    return errors, warnings


def main():
    parser = argparse.ArgumentParser(description="Validate an Agent Skill directory.")
    parser.add_argument("skill_dir", type=Path, help="Path to the skill directory containing SKILL.md")
    parser.add_argument("--strict", action="store_true", help="Treat warnings as errors")
    parser.add_argument("--doddle", action="store_true", help="Enforce DoddleOS v2 SKILL.md + blueprint.yaml checks")
    parser.add_argument("--allow-long", action="store_true", help="Downgrade >500-line cap check")
    args = parser.parse_args()

    errors, warnings = validate(args.skill_dir.resolve(), doddle_mode=args.doddle, allow_long=args.allow_long)
    for w in warnings:
        print(f"WARN: {w}")
    for e in errors:
        print(f"ERR:  {e}")

    status = "PASS" if not errors and (not args.strict or not warnings) else "FAIL"
    print(f"\n[{status}] {args.skill_dir} — {len(errors)} error(s), {len(warnings)} warning(s)")
    if status == "FAIL":
        sys.exit(1)


if __name__ == "__main__":
    main()
