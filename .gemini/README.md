# Gemini CLI commands

These are **generated**. Do not edit them by hand.

Source of truth: `.claude/commands/**/*.md` (Claude Code).

```bash
python3 scripts/port-commands.py          # regenerate
python3 scripts/port-commands.py --check  # fail if stale (runs in CI)
```

## How Gemini CLI sees them

- Project commands: `.gemini/commands/<group>/<name>.toml` → `/group:name`
- Global commands: `~/.gemini/commands/<group>/<name>.toml`
- A subdirectory becomes a **colon** namespace, so `seo/audit.toml` is `/seo:audit`.
- TOML keys: `prompt` (required) and `description` (optional).
- Placeholders: `{{args}}` (text typed after the command), `!{cmd}` (shell output — arguments
  inside are shell-escaped), `@{path}` (file contents).
- `/commands reload` re-scans without restarting; `/commands list` shows what is loaded.

## Getting the skills too

Gemini CLI does **not** read `.claude/skills/`. Copy or link the pack into `.agents/skills/`
(it wins over `.gemini/skills/` in the same scope) or `~/.agents/skills/`:

```bash
mkdir -p .agents/skills
cp -r /path/to/doddle-seo-geo-skills/.claude/skills/* .agents/skills/
```

MCP servers go in `.gemini/settings.json` (project) or `~/.gemini/settings.json` (user):

```bash
gemini mcp add search-console -- npx -y mcp-server-gsc
gemini mcp list
```

**Do not put underscores in a server alias** — the policy parser splits on the first underscore
and rules then fail silently.

Full guide: [`docs/harness-setup.md`](../docs/harness-setup.md).
