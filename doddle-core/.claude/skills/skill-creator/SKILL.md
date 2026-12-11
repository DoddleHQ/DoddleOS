---
name: skill-creator
id: doddle.core.skill-creator
version: 1.0.0
blueprint: ./blueprint.yaml
description: Create, refactor, validate, and evaluate Agent Skills for open-source LLMs across OpenCode, Pi, and DeepSeek Harness, supporting both DoddleOS pack skills (SKILL.md + blueprint.yaml) and standalone portable skills. Use when building a new skill from scratch, porting a Claude skill to OS models, fixing skill triggering issues, or auditing an existing SKILL.md. Do NOT use when executing an existing domain skill to complete a user task or editing general project docs.
---

# Skill Creator (OS-LLM & Cross-Harness)

Build concise, deterministic Agent Skills that trigger reliably and follow instructions without drift on open-source LLMs (DeepSeek, Qwen, GLM, Kimi, Llama) across **OpenCode**, **Pi**, and **DeepSeek Harness**.

## Hard Rules

1. **No subagent dependency.** Pi ships without built-in subagents. Run every step sequentially in the current session unless the user explicitly runs an external CLI eval runner.
2. **Keep `SKILL.md` under 300 lines** (hard spec cap: 500). Move long schemas, rubrics, and examples into `references/`.
3. **Always validate with code.** Never self-certify a skill by eyeballing it. Run `scripts/validate_skill.py` after every edit.
4. **Never fabricate data or tool IDs.** In DoddleOS pack mode, every tool ID must match `doddle.tool.v1.<server>.<tool>` or `doddle.tool.cli.<cli>`, and write tools must sit behind a `gate` node.
5. **Use relative paths only** (`scripts/...`, `references/...`, `assets/...`) so the skill works identically from `.agents/skills/`, `.opencode/skills/`, or `.dsh/skills/`.

## Workflow

Execute these 5 phases in order. Do not skip gates.

### Phase 1: Scope & Target Mode

Determine and confirm these 4 facts before writing files (ask at most 1 concise question if any are unclear):

1. **Mode:**
   - **DoddleOS Pack Skill:** Lives at `<pack>/.claude/skills/<skill-name>/` with `SKILL.md` + `blueprint.yaml` (conforms to `doddle-core/spec/skill-template.md` and `doddle-core/spec/blueprint-schema.md`).
   - **Standalone Portable Skill:** Lives at `.agents/skills/<skill-name>/` (project) or `~/.agents/skills/<skill-name>/` (global) with `SKILL.md` + optional `scripts/`, `references/`, `assets/`.
2. **Skill Name:** Lowercase kebab-case (`a-z`, `0-9`, single `-`), 1–64 chars, identical to its parent folder name.
3. **Target Models & Harnesses:** Which OS models (e.g., DeepSeek, Qwen, GLM) and harnesses (OpenCode, Pi, DeepSeek Harness) must run it.
4. **3 Concrete Prompts:** Two prompts that **must** trigger the skill and one near-miss prompt that **must not** trigger it.

### Phase 2: Design the Trigger & Contract

Read `references/os-llm-authoring-guide.md` before drafting.

1. **Write `description` first (≤1024 chars, ideal 180–450 chars):**
   - Sentence 1: Concrete action + domain objects.
   - Sentence 2: `Use when ...` (specific user intents, file types, or CLI tools).
   - Sentence 3: `Do NOT use when ...` (explicit near-miss exclusions to prevent OS-model over-triggering).
2. **Split deterministic vs. reasoning work:**
   - If a step checks syntax, parses JSON/YAML, counts lines, or transforms structured data, put it in `scripts/` instead of asking the model to do it in prose.
3. **Define the I/O contract:**
   - Explicit required inputs (and what to ask if missing).
   - Explicit output structure (compact headings or JSON schema).

### Phase 3: Draft the Skill Bundle

Create the directory and files for the chosen mode:

- **Standalone Portable Skill:**
  ```text
  .agents/skills/<skill-name>/
  ├── SKILL.md
  ├── references/   # optional: long rubrics, schemas, domain checklists
  ├── scripts/      # optional: deterministic validators or transforms
  └── assets/       # optional: output templates
  ```
- **DoddleOS Pack Skill:**
  ```text
  <pack>/.claude/skills/<skill-name>/
  ├── SKILL.md          # frontmatter: name, id, version, blueprint, description
  └── blueprint.yaml    # id must match SKILL.md; every output produced by a node
  ```
  - Read `doddle-core/spec/skill-template.md` and `doddle-core/spec/blueprint-schema.md` before writing a DoddleOS pack skill.
  - Ensure `frontmatter.id == blueprint.id` (`doddle.<domain>.<skill-name>`).
  - Gate any `writeTools` behind a `type: gate` node with `approvers` and `timeout_s`.

**OS-LLM Writing Rules for `SKILL.md`:**
- Use numbered steps with imperative verbs (`Run`, `Read`, `Stop`, `Output`), not soft prose.
- Put hard stops (`STOP and ask the user if ...`) inline at the exact step where they apply.
- Prefer compact tables over long paragraphs.
- Never reference Claude-only CLI flags or slash-command directories inside portable instructions.

### Phase 4: Deterministic Validation (Gate)

Run the bundled validator from the skill directory or repo root:

```bash
python3 scripts/validate_skill.py <path-to-skill-dir>
```

If creating a **DoddleOS Pack Skill**, also run the repo validator:

```bash
python3 doddle-core/scripts/validate.py --strict
```

**STOP here until `validate_skill.py` exits with `0 errors`.** Fix any errors and address warnings (especially line-count budget, missing `Use when` / `Do NOT use when` triggers, or broken relative links) before proceeding.

### Phase 5: Trigger & Quality Verification

Read `references/eval-schema.md` (or copy `evals/trigger_evals.example.json`) when setting up automated evals.

1. **Create an eval set** (`evals/trigger_evals.json` and `evals/task_evals.json`) with:
   - At least 5 positive trigger queries and 5 near-miss negative queries.
   - 2–3 end-to-end task prompts with deterministic assertions (files created, regex/JSON checks, no fabricated data).
2. **Run trigger & task evals across your target harnesses (Pi, OpenCode, DeepSeek Harness):**
   ```bash
   python3 scripts/run_eval.py --mode trigger --skill-dir <path-to-skill> --eval-file evals/trigger_evals.json
   python3 scripts/run_eval.py --mode task --skill-dir <path-to-skill> --eval-file evals/task_evals.json
   ```
   *(Add `--dry-run` first to verify staging and config wiring without spending tokens.)*
3. **Iterate or auto-optimize `description` on failures:**
   ```bash
   OPENAI_BASE_URL=https://api.deepseek.com/v1 OPENAI_API_KEY=... \
     python3 scripts/optimize_description.py --skill-dir <path-to-skill> --eval-file evals/trigger_evals.json --max-iterations 3 --apply
   ```
   - **Under-triggers:** Add concrete user phrasing or file extensions to `Use when ...` in `description`.
   - **Over-triggers:** Tighten `Do NOT use when ...` with the false-positive domain.
   - **Instruction drift:** Shorten `SKILL.md`, move detail into `references/`, or replace prose rules with a deterministic script in `scripts/`.
