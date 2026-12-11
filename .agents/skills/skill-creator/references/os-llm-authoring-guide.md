# OS-LLM & Cross-Harness Skill Authoring Guide

Reference guide for authoring Agent Skills that perform reliably on open-source LLMs (DeepSeek, Qwen, GLM, Kimi, Llama) across **OpenCode**, **Pi**, and **DeepSeek Harness**.

## 1. Cross-Harness Discovery & Compatibility

All three target harnesses implement the [Agent Skills open specification](https://agentskills.io/specification) and scan `.agents/skills/<skill-name>/SKILL.md` (project) and `~/.agents/skills/<skill-name>/SKILL.md` (global):

| Harness | Project Roots (Priority Order) | Global Roots | Startup Context Injected | Special Rules |
| :--- | :--- | :--- | :--- | :--- |
| **OpenCode** | `.opencode/skills/`, `.claude/skills/`, `.agents/skills/` | `~/.config/opencode/skills/`, `~/.claude/skills/`, `~/.agents/skills/` | `name`, `description` | Returns up to 10 neighboring file paths on load; optional frontmatter: `license`, `compatibility`, `metadata` |
| **Pi** | `.agents/skills/` (walked up to repo root) | `~/.agents/skills/` | `name`, `description`, `path` | No built-in subagents or native MCP; model uses built-in `read` tool on `SKILL.md`; force load via `/skill:<name>` |
| **DeepSeek Harness** | `.dsh/skills/` (100), `.agents/skills/` (200) | `~/.dsh/skills/` (400), `~/.agents/skills/` (500) | Sorted session catalog via `tool-skill` | Watches filesystem live (`watch: true`); non-boolean values in invocation policy fields drop the whole skill |

### Non-Negotiable Spec Rules
- Filename MUST be exact uppercase `SKILL.md`.
- `name`: 1–64 chars, lowercase alphanumeric + single hyphens (`^[a-z0-9]+(-[a-z0-9]+)*$`), MUST match the parent folder name.
- `description`: 1–1024 chars, non-empty.
- Never use Claude-only assumptions (`.claude/commands/`, `claude -p`, mandatory parallel subagents) in portable skills.

## 2. Why OS LLMs Fail on Claude-Style Skills (and How to Fix It)

| Failure Mode | Why It Happens on OS Models | Authoring Fix |
| :--- | :--- | :--- |
| **Under-triggering** | Vague descriptions ("Helps with SEO") lack concrete routing cues in small system-prompt catalogs | Name exact artifacts, file extensions, CLI tools, and user verbs in `Use when ...` |
| **Over-triggering** | Broad keywords match tangential tasks | Add explicit `Do NOT use when ...` boundary clauses to `description` |
| **Mid-prompt instruction drift** | Long narrative `SKILL.md` (>400 lines) causes OS models to skip rules buried in the middle | Keep `SKILL.md` under 300 lines; use numbered phases + bold `STOP` gates; move deep reference tables into `references/` |
| **Sloppy self-validation** | Asking an OS model to "check that YAML/JSON is valid" yields false positives | Put validation in a stdlib Python/Node script under `scripts/` and require running it |
| **Broken file references** | Models guess paths when told "see the guide" | Always write exact relative paths (`references/eval-schema.md`, `scripts/validate_skill.py`) |
| **Subagent assumptions** | Workflow tells the model to "spawn 3 parallel subagents" on Pi | Make single-session sequential execution the default; treat parallel CLI runners as optional |

## 3. Description Formula

Use this 3-part pattern (target 180–450 characters):

```yaml
description: <What the skill produces or changes in 1 crisp clause>. Use when <concrete triggers, file types, or tools>. Do NOT use when <1-2 high-probability near-miss tasks>.
```

**Weak:**
`description: Helps create and improve skills for AI coding agents.`

**Strong:**
`description: Create, validate, and test Agent Skills for OpenCode, Pi, and DeepSeek Harness. Use when authoring a new SKILL.md, porting a Claude skill to OS models, or fixing skill trigger accuracy. Do NOT use when executing an existing domain skill or editing general repo docs.`

## 4. DoddleOS Pack Skill Rules (Mode A)

When creating a skill inside one of the 22 DoddleOS packs (`<pack>/.claude/skills/<skill-name>/`):

1. **Pair of files:** Every skill MUST ship both `SKILL.md` and `blueprint.yaml`.
2. **Required `SKILL.md` frontmatter:** `name`, `id`, `version`, `blueprint: ./blueprint.yaml`, `description`.
3. **ID parity:** `SKILL.md` frontmatter `id` MUST equal `blueprint.yaml` `id` (`doddle.<domain>.<skill-name>`).
4. **Blueprint integrity:**
   - Required top-level keys: `id`, `version`, `kind: skill`, `engine: doddle-os>=1.0`, `inputs`, `outputs`, `nodes`, `on_fail`.
   - Every declared output in `outputs:` MUST be listed in at least one node's `produces: [...]`.
   - Valid node types: `agent`, `tool`, `call`, `gate`.
   - Tool IDs MUST use `doddle.tool.v1.<server>.<tool>` or `doddle.tool.cli.<cli>`.
   - Any write tool MUST sit behind a `gate` node with `approvers:` and `timeout_s:`.
5. **Data reliability:** If an MCP or CLI tool is unavailable, output `⚠️ NOT AVAILABLE — <server> not configured` and never fabricate numbers.
6. **Validation:** Pass BOTH `scripts/validate_skill.py` and `python3 doddle-core/scripts/validate.py --strict`.
