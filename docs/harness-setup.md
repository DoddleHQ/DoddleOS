# Harness Setup — running DoddleOS skills in Claude Code, opencode, Gemini CLI, Codex, Grok, Copilot

> Verified against vendor docs, November 2026. The skills are portable (`SKILL.md` +
> `blueprint.yaml`); what differs per app is **where it looks for skills**, **where it looks for
> commands**, and **how it is told about MCP servers**.
>
> Machine-readable companion: [`doddle-core/registry/harnesses.json`](../doddle-core/registry/harnesses.json)
> — same facts, queryable. Every path and transport below was read from the vendor's own docs.

**Quick links:** [§2 install a pack](#2-install-a-pack) · [§3 MCP servers](#3-mcp-servers) ·
[§3c configure your shell](#3c-configure-your-shell-zsh--bash) ·
[§3d the opencode desktop app](#3d-the-opencode-desktop-app) ·
[step-by-step audit guide](opencode-project-audit.md)

## 1. Discovery paths (the part that trips people up)

### 1a. Hosts with a local filesystem

| App | Project skills | User skills | Project commands | Context file |
|-----|----------------|-------------|------------------|--------------|
| **Claude Code** | `.claude/skills/` | `~/.claude/skills/` | `.claude/commands/**/*.md` | `CLAUDE.md` (+ `AGENTS.md` if configured) |
| **opencode** | `.opencode/skills/`, **`.claude/skills/`**, `.agents/skills/` | `~/.config/opencode/skills/`, `~/.claude/skills/`, `~/.agents/skills/` | `.opencode/commands/**/*.md` (nested → `/group/name`; the legacy singular `command/` is also discovered) + MCP prompts become `/<server>:<prompt>` | `AGENTS.md` only (opencode does **not** fall back to `CLAUDE.md`) |
| **Gemini CLI** | `.gemini/skills/` or `.agents/skills/` | `~/.gemini/skills/` or `~/.agents/skills/` | `.gemini/commands/*.toml` (nested → `/dir:cmd`) | `general.context.fileName` — defaults to `["AGENTS.md", "GEMINI.md"]` |
| **Antigravity CLI** | `.agents/skills/` | `~/.agents/skills/` | `.agents/commands/` | `AGENTS.md` |
| **Codex** (CLI, IDE extension, ChatGPT desktop app) | `.agents/skills/` (walked from cwd up to the repo root) | `~/.agents/skills/` | built-in | `AGENTS.md` |
| **Grok Build** (`grok`) | `.grok/skills/`, **`.agents/skills/`**, **`.claude/skills/`**, `.cursor/skills/` | `~/.grok/skills/`, `~/.agents/skills/`, `~/.claude/skills/` | `.grok/commands/`, `.agents/commands/`, `.claude/commands/` (flat `*.md` → slash command) | `AGENTS.md`, `CLAUDE.md`, `AGENT.md`, `Agents.md` |
| **GitHub Copilot CLI** | **`.github/skills/`**, `.agents/skills/`, **`.claude/skills/`** | `~/.copilot/skills/`, `~/.agents/skills/` | skills *are* slash commands | `AGENTS.md`, `.github/instructions/` |
| **Cursor** | `.cursor/skills/`, `.agents/skills/` | `~/.cursor/skills/` | — | `AGENTS.md`, `.cursor/rules/` |
| **opencode desktop** (macOS/Windows/Linux) | *same as the CLI* — it is a client of the same OpenCode server | *same as the CLI* | *same as the CLI* | `AGENTS.md` |

Skill priority where several are scanned (GitHub Copilot CLI): `.github/skills/` > `.agents/skills/`
> `.claude/skills/` — first match wins for a duplicate name, so a `.claude/skills/` pack is picked
> up with no copy step, and a `.github/skills/` copy would shadow it.

### 1b. Hosts with no local filesystem

| App | Skills | Toolkit (`dseo`) | MCP transport |
|-----|--------|------------------|----------------|
| **Gemini app** (gemini.google.com) | ✗ — tools only | ✗ | remote HTTPS (Streamable HTTP) |
| **ChatGPT web** | ✗ — tools only (a plugin may bundle skills) | ✗ | remote (SSE or Streamable HTTP); local needs OpenAI's Secure MCP Tunnel |
| **Grok chat / Grok Bot** | ✗ — tools only | ✗ (the Bot desktop app *can* run a local "Command" connector) | remote HTTPS custom connector |
| **Microsoft 365 Copilot Chat** | **upload** a `SKILL.md` or a zip | ✗ | remote, admin-governed |
| **Microsoft 365 Agent Builder / Copilot Studio** | **upload** a zip package | ✗ | remote, admin-governed |
| **xAI API** | ✗ — you supply the prompt | ✗ — you execute the CLIs yourself | remote (Streaming HTTP / SSE) |

### 1c. The one-line rule

- Reads `.claude/skills/` → **Claude Code, opencode, Grok Build, GitHub Copilot CLI, Cursor**. Copy once, they all work.
- Reads `.agents/skills/` → **Codex, Gemini CLI, Antigravity CLI**. Copy there.
- Takes an upload → **Microsoft 365 Copilot**. Zip the skill folder, `SKILL.md` at the zip root.
- Has no local shell → **Gemini app, ChatGPT web, Grok chat, M365 Copilot, the xAI API**. The skill prose can be
  uploaded or re-pasted, but the deterministic toolkit needs an MCP server (see §4b).
- Skill folders must be exactly one level deep with the file named exactly `SKILL.md`, and the directory name
  lowercase-with-hyphens. Ours already is.

## 2. Install a pack

A pack install is two separate moves, and confusing them is the usual mistake:

- **get the repo** — once per machine;
- **copy the pack out of it** — once per project.

### 2a. Get the repo — once per machine

```bash
test -d "$HOME/.doddleos/.git" || git clone --depth 1 https://github.com/DoddleHQ/DoddleOS.git "$HOME/.doddleos"
```

Re-running it is harmless — the clone is skipped when it already exists. The clone root **is**
the pack layout: `doddle-seo-geo-skills/`, `wordpress-agent-skills/`, `.opencode/`, `docs/` and
the rest sit directly inside it, with no extra level.

### 2b. Copy a pack into your project — once per project

Run this **from your project folder**. The source is the clone, the destinations are relative to
where you stand:

```bash
PACK="$HOME/.doddleos/doddle-seo-geo-skills"
mkdir -p .claude/skills .claude/agents .agents/skills
rsync -a --ignore-existing "$PACK/.claude/skills/" .claude/skills/
rsync -a --ignore-existing "$PACK/.claude/agents/" .claude/agents/
rsync -a --ignore-existing "$PACK/.claude/skills/" .agents/skills/
```

`--ignore-existing` means **nothing you already have is overwritten** — to take a newer version of
a file, delete it and re-run that line. The trailing `/` on each source copies the *contents* of
that folder, so files land in `.claude/skills/<skill>/`, not `.claude/skills/skills/`. Every pack
ships both skills and agents, so all three lines apply to all of them.

- `.claude/skills/` serves **Claude Code, opencode, GitHub Copilot CLI, Grok Build, Cursor**.
- `.agents/skills/` serves **Codex, Gemini CLI, Antigravity CLI**.

Swap the pack name in `$PACK` for another one — `wordpress-agent-skills`, `doddle-gtm-skills`,
`doddle-marketing-skills` — and the same three lines install it.

> No `rsync`? The equivalent is `cp -Rn "$PACK"/.claude/skills/. .claude/skills/` (and the same
> for `agents/`). macOS's `cp` exits 1 when it skips an existing file — harmless, but noisy.

Or use the bundled helper, which resolves a skill by name across all packs:

```bash
scripts/install-skills.sh <project-dir> <skill> [<skill> ...]
scripts/install-skills.sh <project-dir> --list
scripts/install-skills.sh <project-dir> seo-reporting --toolkit
```

It never overwrites an existing file, brings the pack's `common/` references when the skill uses
them, and `--toolkit` copies the pack's CLI into `<project>/scripts/`.

Keeping one source copy in `.agents/skills/` and linking into `.claude/skills/` is the standard
way to serve both without drift:

```bash
mkdir -p .claude/skills
ln -s ../../.agents/skills/seo-audit .claude/skills/seo-audit
```

### 2c. Packs that ship a toolkit

The skills call the toolkit from the project root, so it goes in `scripts/`:

```bash
mkdir -p scripts
cp -r "$HOME/.doddleos/doddle-seo-geo-skills/scripts/." scripts/
```

The SEO/GEO pack's toolkit is `dseo`; GTM's is `dgtm`; RevOps' is `drev`.

### 2d. Microsoft 365 Copilot takes an upload instead

One zip per skill, `SKILL.md` at the root:

```bash
mkdir -p m365-skills
cd "$HOME/.doddleos/doddle-seo-geo-skills/.claude/skills"
for d in */; do (cd "$d" && zip -r "../../../../m365-skills/${d%/}.zip" . -x '*.DS_Store'); done
```

### 2e. Microsoft 365 upload limits (measured on this repo)

| Limit | Value | This repo |
|-------|-------|-----------|
| Skills per agent | 8 | 32 in the SEO/GEO pack — pick the 8 the agent needs |
| Package size | 50 MB per zip | fine |
| Skill instructions | < 20,000 characters | **6 skills exceed this** (`email-sequence` 28.3k, `marketing-ideas` 27.6k, `marketing-psychology` 25.9k, `pricing-strategy` 25.2k, `competitor-alternatives` 21.6k, `referral-program` 20.6k) — split the body or keep those on a local host |
| Files per package | 350 across all skills | fine |
| Directory depth | 3 | ours is 2 |

Our frontmatter is `name`, `id`, `version`, `blueprint`, `description`, `compatibility` — the
`id`/`version`/`blueprint` keys are extras that the agentskills.io format ignores, so the
`SKILL.md` uploads as-is.

## 3. MCP servers

The GSC server is the one the SEO audit needs. It is a local stdio server, so every app with a
shell runs it the same way — only the config file differs.

```bash
export GOOGLE_APPLICATION_CREDENTIALS="/absolute/path/to/service-account.json"
```

That `export` only lives as long as the shell. To make it permanent, or to skip the shell
entirely and put the path in the harness config, see [§3c](#3c-configure-your-shell-zsh--bash).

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

### opencode — `opencode.json` (servers live under `mcp.servers`)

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

### Codex — `~/.codex/config.toml` (`[mcp_servers.<name>]`)

```bash
codex mcp add search-console --env GOOGLE_APPLICATION_CREDENTIALS="$GOOGLE_APPLICATION_CREDENTIALS" -- npx -y mcp-server-gsc
codex mcp list
```

```toml
[mcp_servers.search-console]
command = "npx"
args = ["-y", "mcp-server-gsc"]
env_vars = ["GOOGLE_APPLICATION_CREDENTIALS"]
startup_timeout_sec = 30
```

The Codex CLI, the IDE extension and the ChatGPT desktop app share this one file. A project may
carry its own `.codex/config.toml`, but Codex only reads it in a **trusted** project.

> **Sandbox:** Codex sandboxes with the network off by default, so a crawl finds nothing. Set
> `network_access = true` under `[sandbox_workspace_write]` in `~/.codex/config.toml`.

### Grok Build — `~/.grok/config.toml` (`[mcp_servers.<name>]`)

```bash
grok mcp add search-console -- npx -y mcp-server-gsc
grok mcp add --scope project search-console -- npx -y mcp-server-gsc   # writes .grok/config.toml
grok mcp list
grok mcp doctor search-console     # diagnose a server that starts but won't connect
grok inspect                        # every loaded server and where it came from
```

```toml
[mcp_servers.search-console]
command = "npx"
args = ["-y", "mcp-server-gsc"]
env = { GOOGLE_APPLICATION_CREDENTIALS = "${GOOGLE_APPLICATION_CREDENTIALS}" }
startup_timeout_sec = 30   # cold `npx` start-ups need more than the default
```

`${VAR}` and `${VAR:-default}` expand in `command`, `args`, `env`, `url` and `headers`, so the
credential stays in the environment. Grok also merges MCP servers from `~/.claude.json`,
`.cursor/mcp.json` and a project `.mcp.json` — below `config.toml` in priority — so a root
`.mcp.json` serves Grok Build, GitHub Copilot CLI and Claude Code at once. Tools are namespaced
`<server>__<tool>`.

### GitHub Copilot CLI — `~/.copilot/mcp-config.json` (project: `.mcp.json` or `.github/mcp.json`)

```bash
copilot mcp add search-console --env GOOGLE_APPLICATION_CREDENTIALS="$GOOGLE_APPLICATION_CREDENTIALS" -- npx -y mcp-server-gsc
copilot mcp list
```

```json
{
  "mcpServers": {
    "search-console": {
      "type": "local",
      "command": "npx",
      "args": ["-y", "mcp-server-gsc"],
      "env": { "GOOGLE_APPLICATION_CREDENTIALS": "${GOOGLE_APPLICATION_CREDENTIALS}" },
      "tools": ["*"]
    }
  }
}
```

`$VAR`, `${VAR}` and `${VAR:-default}` expand in `env` and `headers`. The GitHub MCP server is
built in — no configuration needed. Project-level `.mcp.json` / `.github/mcp.json` win over the
user file when names clash, and load only once you trust the folder.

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

Grok Build reads `.claude/commands/` natively: a flat `*.md` file becomes a slash command named
after the file. Our commands live in `.claude/commands/seo/audit.md` (a subdirectory), so Grok
Build will not pick them up as `/seo/audit` — ask for the skill by name, or copy the command
files flat into `.grok/commands/`.

## 3c. Configure your shell (zsh / bash)

Two different kinds of setup live in two different places:

| What | Where it goes | Why |
|------|---------------|-----|
| **Tool config** — server names, commands, transport | the harness's own file: `.mcp.json`, `opencode.json`, `~/.codex/config.toml`, `~/.grok/config.toml`, `~/.copilot/mcp-config.json` | per-harness, safe to commit |
| **Tool credentials** — the path to your service-account key | your **shell profile**, or the config file itself | per-machine, secret, never committed |

### Which profile file?

| Shell | Interactive shells | Login shells | Every zsh shell |
|-------|-------------------|--------------|----------------|
| zsh (macOS default) | `~/.zshrc` | `~/.zprofile` | `~/.zshenv` |
| bash | `~/.bashrc` | `~/.bash_profile` (macOS) / `~/.profile` (Linux) | — |

`~/.zshrc` is read by Terminal, iTerm, and VS Code's integrated terminal. Apps launched from
**Finder or the Dock read neither** — an env var exported in your profile is invisible to them.
If a harness is launched that way, use Option B.

### Option A — credentials in your shell profile (one edit, every harness)

Add this to `~/.zshrc` (zsh) or `~/.bashrc` (bash):

```bash
export GOOGLE_APPLICATION_CREDENTIALS="$HOME/gsc-service-account.json"
```

Put it in `~/.zshenv` instead if non-interactive zsh shells also need it (scripts, some
launchers).

Then open a **new** shell — `exec zsh` — because a running shell keeps the environment it
started with.

### Option B — the path straight in the harness config (no shell involved)

Claude Code — `.claude/.mcp.json`:

```json
"env": { "GOOGLE_APPLICATION_CREDENTIALS": "/Users/you/gsc-service-account.json" }
```

opencode — `opencode.json`:

```json
"environment": { "GOOGLE_APPLICATION_CREDENTIALS": "/Users/you/gsc-service-account.json" }
```

Codex — `~/.codex/config.toml`:

```toml
[mcp_servers.search-console.env]
GOOGLE_APPLICATION_CREDENTIALS = "/Users/you/gsc-service-account.json"
```

Grok Build — `~/.grok/config.toml`:

```toml
[mcp_servers.search-console.env]
GOOGLE_APPLICATION_CREDENTIALS = "/Users/you/gsc-service-account.json"
```

GitHub Copilot CLI — `~/.copilot/mcp-config.json`:

```json
"env": { "GOOGLE_APPLICATION_CREDENTIALS": "/Users/you/gsc-service-account.json" }
```

**Which one:** Option B when you use a single harness, or when the harness is launched from the
Dock. Option A when you use several harnesses on one machine and want one edit to cover them.

Either way, keep the key out of git:

```bash
printf '%s\n' "$HOME/gsc-service-account.json" >> .gitignore
```

### Put `dseo` on PATH (optional)

The skills call `python3 scripts/dseo …` from the project root, so this is convenience only.
Add to `~/.zshrc` (zsh) or `~/.bashrc` (bash):

```bash
export PATH="$HOME/.local/bin:$PATH"
```

Then add a **wrapper**, not a symlink — a symlink points at one project's copy, so `dseo` breaks
the moment you work somewhere else:

```bash
mkdir -p ~/.local/bin
cat > ~/.local/bin/dseo <<'SH'
#!/bin/sh
dir=$(pwd)
while [ "$dir" != "/" ]; do
  if [ -f "$dir/scripts/dseo" ]; then
    exec python3 "$dir/scripts/dseo" "$@"
  fi
  dir=$(dirname "$dir")
done
echo "dseo: no scripts/dseo found in this project or any parent directory" >&2
exit 127
SH
chmod +x ~/.local/bin/dseo
```

It finds the nearest `scripts/dseo` from your working directory upwards, so it works in the
project root and in any subdirectory, and exits 127 with a clear message outside a project.

### Give a GUI-launched app a PATH (macOS)

Dock-launched apps get their PATH from `/etc/paths` and `/etc/paths.d/*` — not from your shell
profile. If an app cannot find a binary that lives somewhere else, hand it the PATH directly:

```bash
launchctl setenv PATH "$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
```

Quit and reopen the app afterwards. This is session-scoped; re-run it after a reboot, or set it
in a launch agent if you want it permanent.

### zsh: make `#` comments work again

zsh ships with `interactive_comments` **off**, so a `#` line pasted into the prompt is executed
as a command (`zsh: command not found: #`). Add this to `~/.zshrc`:

```bash
setopt interactive_comments
```

bash has this on by default — the difference is zsh-only.

### Verify the whole thing

```bash
echo "$GOOGLE_APPLICATION_CREDENTIALS"
ls -l "$GOOGLE_APPLICATION_CREDENTIALS"
command -v dseo
python3 scripts/dseo doctor >/dev/null && echo "toolkit: ok"
```

`command -v dseo` prints nothing if you skipped the PATH step — that is expected and harmless.

## 3d. The opencode desktop app

The desktop app (macOS, Windows, Linux) is **a client of the same OpenCode server** the terminal
talks to — it owns nothing extra. Project config (`opencode.json`), `.opencode/commands/`,
`.claude/skills/`, MCP servers and providers are the same files, so **every install step in §2
applies unchanged**. Three things differ.

**1. It is the primary surface for desktop-only work.** Install it with
`brew install --cask opencode-desktop`, or download the DMG/EXE/deb/rpm/AppImage from
[opencode.ai/download](https://opencode.ai/download). It opens a project folder, runs sessions in
tabs, shows diffs, and has a **built-in terminal tab beside the session** — so the one-time file
copy can be done inside the app instead of a separate Terminal window.

**Point the app at the folder, in this order.**

1. **Before you copy anything** — menu **Open Project** (command palette → Project → *Open
   project*) → choose the folder. The app has to know the directory before its contents matter.
2. **After you copy the pack in** — run **Reload configuration** in the command palette: it
   reloads agents, commands, **skills**, MCP servers and plugins from your config. Then start a
   new session.

Skills and commands are discovered **per project directory**: a folder the app has never opened as
a project shows nothing, even when every file is in place on disk. The proof it worked is typing
`/` in the composer — the project's slash commands should be listed. A file copy alone is not
enough, and an "Open Project" alone is not enough either; you need both halves. Note that the
server scans a directory's sources the first time it is opened, so the very first read can come
back empty — reload once more before concluding the install failed.

**2. A Dock-launched app reads neither `~/.zshrc` nor `~/.zprofile`.** Environment variables
exported in your shell profile are invisible to it:

- Put the credential **path literally** in the config. `opencode mcp add --env
  GOOGLE_APPLICATION_CREDENTIALS="$HOME/gsc-service-account.json"` writes the *expanded absolute
  path*, not a `{env:...}` placeholder — so it works from the Dock. Do not "improve" it into
  `{env:GOOGLE_APPLICATION_CREDENTIALS}`: that reintroduces the dependency on a shell.
- The MCP server's own command must resolve from the app's PATH. macOS builds the GUI PATH from
  `/etc/paths` and `/etc/paths.d/*` — check `cat /etc/paths` and keep the binary in one of those
  directories, or use its absolute path in `command`.

**3. Manage servers from the app.** **Extensions** holds MCP servers, plugins and skills in one
menu, and writes the same config file the CLI writes.

The app's built-in terminal tab and browser are for *you*; the agent's shell tool runs on the
server, in the project directory.

## 4. Running the SEO audit in each app

The audit is a **skill**, so it activates on intent in every app:

> "Audit https://example.com using Search Console" → matches `seo-audit` / `seo-reporting`.

| App | How you invoke it | What you get |
|-----|-------------------|--------------|
| Claude Code | `/seo:project-audit https://example.com sc-domain:https://example.com` | Full flow + the slash-command workflow |
| opencode | `/seo/project-audit https://example.com sc-domain:https://example.com` — opencode namespaces with `/`, not `:` — or `@seo-audit` to force the skill | The slash-command workflow + MCP tools |
| Gemini CLI | Ask in plain language (Gemini activates skills via `activate_skill` and asks you to approve) | Same skill body + MCP tools; `/seo:*` needs TOML conversion |
| Codex | Ask in plain language, or `$seo-audit` | Skill body + MCP tools; no command files |
| Grok Build | Ask in plain language, or `/seo-audit` | Skill body + MCP tools; `/skills` lists what was discovered |
| GitHub Copilot CLI | Ask in plain language, or `/seo-audit` | Skill body + MCP tools; `/skills list`, `/skills info <name>` |
| opencode desktop | Type `/seo/project-audit …` in the composer | Same skill body + MCP tools; sessions in tabs, diffs, built-in terminal beside the session |
| Cursor | Ask in plain language | Skill body + MCP tools |

opencode names MCP tools `<server>_<tool>` (so `search-console_get_search_analytics`); Gemini
CLI uses `mcp_<server>_<tool>`; Grok Build uses `<server>__<tool>`. Our skills reference
**logical** tool IDs (`doddle.tool.v1.gsc.getSearchAnalytics`) in the blueprint, and the agent maps
them to whatever the host exposes — that mapping is the agent's job, and the fallback is
`⚠️ NOT AVAILABLE — configure Search Console`.

A full, copy-pasteable setup — install the pack, wire Search Console, run the audit — is in
[`docs/opencode-project-audit.md`](opencode-project-audit.md).

## 4b. Hosted apps — Gemini app, ChatGPT web, Grok chat, M365 Copilot (no local shell)

Some hosts have **no local shell and no local skills folder**. Verified November 2026:

| Host | Local skills | Local `dseo` | MCP transport | Who can connect |
|-------|--------------|---------------|----------------|-----------------|
| **Gemini app** (gemini.google.com) | ✗ | ✗ | **remote HTTPS only** (Streamable HTTP) | Personal Google account, **18+, US-based, English only, Keep Activity on**. Work/school accounts cannot. Teams use Gemini Enterprise (admin adds the server, Streamable HTTP, no auto-registration) |
| **ChatGPT web** | ✗ | ✗ | **remote only** (SSE or Streamable HTTP); local servers need OpenAI's **Secure MCP Tunnel** | Pro = read/fetch only; **Business/Enterprise/Edu = write tools + admin publishing + RBAC**; Free/Plus not listed |
| **ChatGPT desktop** | ✓ (Codex settings) | ✓ | remote + **local stdio** | — |
| **Grok chat / Grok Bot** | ✗ | ✗ | remote HTTPS custom connector (`grok.com/connectors` → New Connector → Custom); the Bot desktop app can add a **Command** connector that runs on the Bot's computer | Grok Business/Enterprise: an admin provisions connectors at `console.x.ai`; the team MCP allowlist is Enterprise only |
| **Microsoft 365 Copilot Chat** | upload only | ✗ | remote, registered in the M365 admin center | Copilot (Premium) licence; tenants with Purview Information Barriers excluded |
| **Codex CLI / IDE** | ✓ `.agents/skills` | ✓ | stdio + remote | — |

Two consequences:

1. **The skills do not travel to these hosts on their own.** They are folders on your machine.
   Either package them (a chat skill upload, a ChatGPT plugin) or expose the capability as an MCP
   server — which is what those hosts can actually call.
2. **The deterministic toolkit is the blocker, not the prose.** `dseo` needs Python 3.9+ and
   network egress; a hosted chat has neither. Two ways around it:
   - **Tunnel your local server.** Run the toolkit as a local MCP server and expose it through
     OpenAI's Secure MCP Tunnel (ChatGPT), your own public HTTPS endpoint (Gemini, Grok chat), or
     the Grok Bot desktop app's Command connector. The arithmetic stays on your machine; only the
     tool calls travel.
   - **Deploy the toolkit as a hosted MCP server.** Same `dseo` code, served over Streamable
     HTTP. This is the supported path for the Gemini app, ChatGPT, Grok chat and M365 Copilot.

Either way, the audit output is the same envelope — the host model still narrates, the toolkit
still computes. Add `readOnlyHint` annotations on every tool: Gemini shows safety badges from
them, Gemini and ChatGPT both ask the user to confirm write actions, and the xAI API lets you
restrict a remote MCP server with `allowed_tools` (use it to expose read-only tools only).

### 4c. M365 Copilot specifics

- Skills are uploaded, not discovered: **Agents → More agents → Add → Upload skill** (a standalone
  `SKILL.md` or a zip with `SKILL.md` at the root).
- Copilot Chat supports the **agentskills.io** `SKILL.md` format, so our skill folders upload
  unchanged.
- An M365 admin can distribute a skill to the organisation through **Agents → Tools → Registry**:
  upload the manifest, scope it to users or groups, install.
- **MCP governance is separate from plugin/skill governance.** An admin approves MCP requests and
  can enable or disable individual tools inside a server. Skills and MCP servers are installed
  independently.
- Eight skills per agent, 50 MB per package, 20,000 characters of instructions — see the measured
  table in §2a.

## 4c. Enforcing a skill

Installing a skill makes it **discoverable**; it does not make the agent use it. There are three
levels, and only the last one is a guarantee:

| Level | What you control | How |
|-------|------------------|-----|
| **Install** | The skill is on disk where the host looks | Copy it in (§1, §2) — `scripts/install-skills.sh <project> <skill> ...` |
| **Invoke** | The skill is selected for this turn | Automatic from `description`, or explicit: `@skill-id` (opencode), `/skill-id` (Claude Code, Copilot, Grok), `$skill-id` (Codex) |
| **Enforce** | The skill is actually applied | Instructions, permissions, and deterministic checks — below |

### Instruct (the default-behaviour lever)

The host reads the project's context file at the start of every session. Put the rule there —
`AGENTS.md` (opencode, Codex, Grok Build, Copilot CLI) or `CLAUDE.md` (Claude Code):

```markdown
## Working rules
- Run every draft through `content-humanizer` before returning it.
- Score a page with `geo-citability` before claiming it is AI-citeable.
```

This is advisory: the model follows it most of the time, not always.

### Permissions (opencode)

`opencode.json` can allow, ask or deny a skill by id before it loads:

```json
{
  "permissions": [
    { "action": "skill", "resource": "*", "effect": "allow" },
    { "action": "skill", "resource": "skill-creator", "effect": "ask" }
  ]
}
```

`allow` loads without prompting, `ask` prompts, `deny` hides it from the model and rejects loading.
The same rules under `agents.<id>.permissions` apply to one agent only.

### Hide a skill from auto-selection

The opposite lever: keep a skill installed but out of the model's list, so it only loads when you
ask for it by id. In its frontmatter:

```yaml
metadata:
  opencode/autoinvoke: false
```

`disable-model-invocation: true` has the same effect in hosts that read it. In opencode,
`opencode/autoinvoke` wins when both are set.

### Deterministic enforcement (the only real guarantee)

The model cannot be forced, but the skill's **scripts** can be. Run them in a pre-commit hook or
CI so a bad artifact fails the build:

```bash
python3 .claude/skills/content-humanizer/scripts/slop_lint.py draft.md --json
python3 .claude/skills/skill-creator/scripts/validate_skill.py .claude/skills/my-skill --strict
python3 scripts/dseo citability page.html --json
```

A check that exits non-zero on `slop_score > 15`, a validator error or a missing citability signal
is enforcement; the instruction in `AGENTS.md` only makes the agent likely to comply.

## 5. The toolkit needs shell access, not MCP

`dseo` is a local Python script, so it needs two things in the host:

1. **Python 3.9+** on the machine running the agent.
2. **Network egress to the audited site** (and to any public search/doc endpoint a command names).
   `dseo` does not write anything — it fetches, parses, and computes.

In a sandboxed host (Gemini's docker sandbox, a CI container), confirm the site is reachable
from inside the sandbox before trusting a crawl result, and use the private/local mode the skill
documents for staging hosts. Codex sandboxes with the network off by default (§3, Codex).

## 6. What stays portable

- `SKILL.md` bodies, `references/`, and `blueprint.yaml` — identical everywhere.
- The `drev` / `dgtm` / `dseo` CLIs — identical everywhere (they are local Python).
- The response contract, the data-reliability rules, and the `⚠️ NOT AVAILABLE` discipline.
- The `doddle.tool.*` logical IDs in blueprints.

What does not travel: slash-command files (three different formats), MCP server config location,
and the wrapper the host uses for tool names.
