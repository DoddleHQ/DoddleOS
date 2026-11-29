# opencode commands

These are **generated**. Do not edit them by hand.

Source of truth: `.claude/commands/**/*.md` (Claude Code).

```bash
python3 scripts/port-commands.py          # regenerate
python3 scripts/port-commands.py --check  # fail if stale (runs in CI)
```

## How opencode sees them

- Project commands: `.opencode/commands/<group>/<name>.md`
- Global commands: `~/.config/opencode/commands/<group>/<name>.md`
- **Nested paths become slash-namespaced command names** — `.opencode/commands/seo/audit.md`
  runs as `/seo/audit` (opencode uses `/`, not the `:` that Gemini CLI and Claude Code use).
- Frontmatter sets `description`; the body is the prompt template.
- Arguments use `$ARGUMENTS` (or `$1`, `$2` …). Shell output uses `` !`command` `` and file
  references use `@path`.

## Getting the skills too

opencode reads `.claude/skills/` directly, so a pack copied the way our README says works with no
extra step. MCP servers go in `opencode.json` under `mcp.servers`:

```bash
opencode mcp add search-console --env GOOGLE_APPLICATION_CREDENTIALS="$GOOGLE_APPLICATION_CREDENTIALS" -- npx -y mcp-server-gsc
opencode mcp list
```

Full guide: [`docs/harness-setup.md`](../../docs/harness-setup.md).
