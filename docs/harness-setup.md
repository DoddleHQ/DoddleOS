# Harness Setup — running DoddleOS skills in Claude Code, opencode, and Gemini CLI

> Verified against vendor docs, November 2026. The skills are portable (`SKILL.md` + a
> `blueprint.yaml`); what differs per app is **where it looks for skills**, **where it looks for
> commands**, and **how it is told about MCP servers**.

## 1. Discovery paths (the part that trips people up)

| App | Project skills | User skills | Project commands | Context file |
|-----|----------------|-------------|------------------|--------------|
| **Claude Code** | `.claude/skills/` | `~/.claude/skills/` | `.claude/commands/**/*.md` | `CLAUDE.md` (+ `AGENTS.md` if configured) |
| **opencode** | `.opencode/skills/`, **`.claude/skills/`**, `.agents/skills/` | `~/.config/opencode/skills/`, `~/.claude/skills/`, `~/.agents/skills/` | `.opencode/command/*.md` (+ MCP prompts become `/<server>:<prompt>`) | `AGENTS.md` only (V2 does **not** fall back to `CLAUDE.md`) |
| **Gemini CLI** | `.gemini/skills/` or `.agents/skills/` | `~/.gemini/skills/` or `~/.agents/skills/` | `.gemini/commands/*.toml` (nested → `/dir:cmd`) | `general.context.fileName` — defaults to `["AGENTS.md", "GEMINI.md"]` |
| Codex (for reference) | `.agents/skills/` | `~/.agents/skills/` | built-in | `AGENTS.md` |

Key consequences:

- **opencode reads `.claude/skills/` directly.** A pack copied the way our README says works in
  opencode with no edits.
- **Gemini CLI does not read `.claude/skills/`.** Copy or link the skills into `.agents/skills/`
  (it wins over `.gemini/skills/` inside the same scope).
- **Only Claude Code reads our `.claude/commands/*.md` slash commands.** opencode wants
  `.opencode/command/*.md`; Gemini CLI wants TOML in `.gemini/commands/`. Everywhere else, ask for
  the skill by name or by intent — the skill description is what the model matches on.
- Skill folders must be exactly one level deep with the file named exactly `SKILL.md`.

## 2. Install a pack

```bash
# Claude Code and opencode (both read .claude/skills/)
mkdir -p .claude/skills
cp -r /path/to/doddle-seo-geo-skills/.claude/skills/* .claude/skills/
cp -r /path/to/doddle-seo-geo-skills/.claude/agents/*.md .claude/agents/

# Gemini CLI (and Codex) — .agents/skills/ is the interoperable path
mkdir -p .agents/skills
cp -r /path/to/doddle-seo-geo-skills/.claude/skills/* .agents/skills/
```

Keeping one source copy in `.agents/skills/` and linking into `.claude/skills/` is the standard
way to serve both without drift:

```bash
mkdir -p .claude/skills
ln -s ../../.agents/skills/seo-audit .claude/skills/seo-audit
```

## 3. MCP servers

The GSC server is the one the SEO audit needs. It is a local stdio server, so every app runs it
the same way — only the config file differs.

```bash
export GOOGLE_APPLICATION_CREDENTIALS="/absolute/path/to/service-account.json"
```

### Claude Code — `.claude/.mcp.json`

```json
{
  "mcpServers": {
    "search-console": {
      "command": "npx",
      "args": ["-y", "mcp-server-gsc"],
      "env": { "GOOGLE_APPLICATION_CREDENTIALS": "${GOOGLE_APPLICATION_CREDENTIALS}" }
    }
  }
}
```

### opencode — `opencode.json` (V2: servers live under `mcp.servers`)

```json
{
  "$schema": "opencode.ai/config.json",
  "mcp": {
    "servers": {
      "search-console": {
        "type": "local",
        "command": ["npx", "-y", "mcp-server-gsc"],
        "environment": { "GOOGLE_APPLICATION_CREDENTIALS": "{env:GOOGLE_APPLICATION_CREDENTIALS}" }
      }
    }
  }
}
```

Or from the shell:

```bash
opencode mcp add search-console --env GOOGLE_APPLICATION_CREDENTIALS="$GOOGLE_APPLICATION_CREDENTIALS" -- npx -y mcp-server-gsc
opencode mcp list        # status
/mcps                     # connect / authenticate inside the TUI
```

### Gemini CLI — `.gemini/settings.json` (project) or `~/.gemini/settings.json` (user)

```json
{
  "mcpServers": {
    "search-console": {
      "command": "npx",
      "args": ["-y", "mcp-server-gsc"],
      "env": { "GOOGLE_APPLICATION_CREDENTIALS": "${GOOGLE_APPLICATION_CREDENTIALS}" }
    }
  }
}
```

Or from the shell:

```bash
gemini mcp add search-console -- npx -y mcp-server-gsc
gemini mcp list          # status
/mcp list                 # inside a session
```

Gemini CLI transport rules: `command` → stdio, `url` → SSE, `httpUrl` → Streamable HTTP
(precedence `httpUrl` > `url` > `command`). **Do not put underscores in a server alias** — the
policy parser splits on the first underscore and rules then fail silently.

## 3b. Slash-command ports (generated)

This repo ships the same 16 SEO/GEO commands in three formats:

| Host | Location | Invoked as | Arguments |
|------|----------|-------------|-----------|
| Claude Code | `.claude/commands/<group>/<name>.md` | `/seo:audit` | typed after the name |
| opencode | `.opencode/commands/<group>/<name>.md` | `/seo/audit` | `$ARGUMENTS` |
| Gemini CLI | `.gemini/commands/<group>/<name>.toml` | `/seo:audit` | `{{args}}` |

Note the naming difference: opencode namespaces with `/`, Gemini CLI and Claude Code with `:`.

The opencode and Gemini files are **generated** from the Claude Code source — never edit them by
hand:

```bash
python3 scripts/port-commands.py          # regenerate both ports
python3 scripts/port-commands.py --check  # fails if the tree is stale (runs in CI)
```

## 4. Running the SEO audit in each app

The audit is a **skill**, so it activates on intent in every app:

> "Audit https://example.com using Search Console" → matches `seo-audit` / `seo-reporting`.

| App | How you invoke it | What you get |
|-----|-------------------|--------------|
| Claude Code | `/seo:project-audit https://example.com sc-domain:https://example.com` | Full flow + the slash-command workflow |
| opencode | Ask in plain language, or `@seo-audit` (skills are forced with `@skill-id`) | The skill body + MCP tools; no `/seo:*` command (those are Claude Code files) |
| Gemini CLI | Ask in plain language (Gemini activates skills via `activate_skill` and asks you to approve) | Same skill body + MCP tools; `/seo:*` needs TOML conversion |

opencode names MCP tools `<server>_<tool>` (so `search-console_get_search_analytics`); Gemini
CLI uses `mcp_<server>_<tool>`. Our skills reference **logical** tool IDs
(`doddle.tool.v1.gsc.getSearchAnalytics`) in the blueprint, and the agent maps them to whatever
the host exposes — that mapping is the agent's job, and the fallback is
`⚠️ NOT AVAILABLE — configure Search Console`.

## 4b. Hosted apps — Gemini app, ChatGPT web (no local shell)

Some hosts have **no local shell and no local skills folder**. Verified November 2026:

| Host | Local skills | Local `dseo` | MCP transport | Who can connect |
|-------|--------------|---------------|----------------|-----------------|
| **Gemini app** (gemini.google.com) | ✗ | ✗ | **remote HTTPS only** (Streamable HTTP) | Personal Google account, **18+, US-based, English only, Keep Activity on**. Work/school accounts cannot. Teams use Gemini Enterprise (admin adds the server, Streamable HTTP, no auto-registration) |
| **ChatGPT web** | ✗ | ✗ | **remote only** (SSE or Streamable HTTP); local servers need OpenAI's **Secure MCP Tunnel** | Pro = read/fetch only; **Business/Enterprise/Edu = write tools + admin publishing + RBAC**; Free/Plus not listed |
| **ChatGPT desktop** | ✓ (Codex settings) | ✓ | remote + **local stdio** | — |
| **Codex CLI / IDE** | ✓ `.agents/skills` | ✓ | stdio + remote | — |

Two consequences:

1. **The skills do not travel to Gemini app or ChatGPT web on their own.** They are folders on
   your machine. Either package them (ChatGPT plugins can bundle skills) or expose the
   capability as an MCP server — which is what those hosts can actually call.
2. **The deterministic toolkit is the blocker, not the prose.** `dseo` needs Python 3.9+ and
   network egress; a hosted chat has neither. Two ways around it:
   - **Tunnel your local server.** Run the toolkit as a local MCP server and expose it through
     OpenAI's Secure MCP Tunnel (ChatGPT) or your own public HTTPS endpoint (Gemini). The
     arithmetic stays on your machine; only the tool calls travel.
   - **Deploy the toolkit as a hosted MCP server.** Same `dseo` code, served over Streamable
     HTTP. This is the supported path for the Gemini app and for teams on Gemini Enterprise.

Either way, the audit output is the same envelope — the host model still narrates, the toolkit
still computes. Add `readOnlyHint` annotations on every tool: Gemini shows safety badges from
them, and Gemini and ChatGPT both ask the user to confirm write actions.

## 5. The toolkit needs shell access, not MCP

`dseo` is a local Python script, so it needs two things in the host:

1. **Python 3.9+** on the machine running the agent.
2. **Network egress to the audited site** (and to any public search/doc endpoint a command names).
   `dseo` does not write anything — it fetches, parses, and computes.

In a sandboxed host (Gemini's docker sandbox, a CI container), confirm the site is reachable
from inside the sandbox before trusting a crawl result, and use the private/local mode the skill
documents for staging hosts.

## 6. What stays portable

- `SKILL.md` bodies, `references/`, and `blueprint.yaml` — identical everywhere.
- The `drev` / `dgtm` / `dseo` CLIs — identical everywhere (they are local Python).
- The response contract, the data-reliability rules, and the `⚠️ NOT AVAILABLE` discipline.
- The `doddle.tool.*` logical IDs in blueprints.

What does not travel: slash-command files (three different formats), MCP server config location,
and the wrapper the host uses for tool names.
