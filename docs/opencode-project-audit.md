# Full SEO project audit in opencode — step by step

> **Desktop-first.** The opencode desktop app is the primary surface here. The only Terminal
> work is a one-time file copy — and the app has its own **built-in terminal tab** if you would
> rather stay inside it. Verified November 2026 against opencode's desktop, MCP and commands
> docs.
>
> Every shell block here is **paste-ready and comment-free**. (zsh runs a `#` line as a command,
> because `interactive_comments` is off by default — see
> [harness-setup.md §3c](harness-setup.md#3c-configure-your-shell-zsh--bash).)

The audit has two halves, and only one of them needs credentials:

| Half | Source | If it is missing |
|------|--------|------------------|
| **Measured crawl** — indexability, schema, citability, technical | `dseo` (local Python, deterministic) | nothing — it always works with a shell |
| **Search layer** — clicks, impressions, CTR, position, winners/losers | Search Console (live MCP) or a GSC export | the audit is crawl-only and says so in its headline |

---

## What you need first

- [ ] The **opencode desktop app** — [opencode.ai/download](https://opencode.ai/download) (macOS `.dmg`, Windows `.exe`, Linux `.deb`/`.rpm`/`.AppImage`) or `brew install --cask opencode-desktop`
- [ ] A model provider — connect it inside the app
- [ ] **Python 3.9+** and **Node 18+** (for `npx`) on the machine
- [ ] Your site publicly crawlable
- [ ] *(optional, Step 6)* a Google Search Console property

---

## Step 1 — Open your project in the app

Launch the app → menu **Open Project** (or the command palette → Project → *Open project*) →
choose your project folder. It appears under **Projects**; sessions run in tabs beside it.

Then, in the app's command palette, run **Reload configuration** — it reloads agents, commands,
**skills**, MCP servers and plugins from your config. Start a **new session** in the project
afterwards.

> **Skills and commands are discovered per project directory.** A folder the app has never opened
> as a project shows nothing, even when every file is in place on disk. Copying the pack in
> Terminal is only half the job — the app has to be pointed at the folder.

**Verify in one second:** type `/` in the composer. You should see `seo/project-audit`,
`seo/audit`, `seo/reporting`, `seo/keywords` and the rest. If you see them, the skills and
commands are live.

This is worth knowing once: the desktop app is **a client of the same OpenCode server** the
terminal talks to. It owns nothing extra — your project config (`opencode.json`), your
`.opencode/commands/`, your `.claude/skills/`, your MCP servers and your provider are the *same
files*. So anything you set up in the app is visible in the terminal, and the other way round.

---

## Step 2 — Install the SEO pack into the project (one-time copy)

Open the **terminal tab beside your session** in the app (or Terminal.app), make sure you are in
your project folder, and paste this block:

```bash
pwd
```

`pwd` must print your project directory. Then:

```bash
test -d "$HOME/.doddleos/.git" || git clone --depth 1 https://github.com/DoddleHQ/DoddleOS.git "$HOME/.doddleos"
```

```bash
mkdir -p .claude/skills .claude/agents .opencode/commands/seo scripts
rsync -a --ignore-existing "$HOME/.doddleos/doddle-seo-geo-skills/.claude/skills/" .claude/skills/
rsync -a --ignore-existing "$HOME/.doddleos/doddle-seo-geo-skills/.claude/agents/" .claude/agents/
rsync -a --ignore-existing "$HOME/.doddleos/doddle-seo-geo-skills/scripts/" scripts/
rsync -a --ignore-existing "$HOME/.doddleos/.opencode/commands/seo/" .opencode/commands/seo/
```

What each line does:

| Line | Result |
|------|--------|
| `mkdir -p … scripts` | creates the four destinations **before** copying, so nothing nests into `scripts/scripts` |
| `.claude/skills/` | 32 skills + the shared `common/` folder — opencode reads `.claude/skills/` directly, no conversion needed |
| `.claude/agents/` | 5 agent definitions |
| `scripts/` | the `dseo` toolkit, at the project root, because the skills call `python3 scripts/dseo …` |
| `.opencode/commands/seo/` | the slash-command ports, including `project-audit.md` |

**`--ignore-existing` means nothing you already have is overwritten.** To take a newer version of
a file, delete it and re-run the line.

> No `rsync`? The equivalent is `cp -Rn <source>/. <destination>/`. macOS's `cp` exits 1 when it
> skips an existing file — harmless, but noisy.

---

## Step 3 — Smoke test

```bash
test -f .opencode/commands/seo/project-audit.md && echo "command port: ok" || echo "command port: MISSING"
python3 scripts/dseo doctor >/dev/null && echo "toolkit: ok" || echo "toolkit: FAILED"
```

Two checks, and they are the only two that matter:

- **the command port exists** — the `/seo/project-audit` workflow is in place;
- **`dseo doctor` exits 0** — the toolkit imports, the interpreter is new enough, and the scripts
  landed where the skills expect them.

A skill *count* proves nothing: a project that already has its own skills has a different number
every time, and the count says nothing about whether the audit can run.

To see the full toolkit report:

```bash
python3 scripts/dseo doctor
```

---

## Step 4 — Connect a model provider

Inside the app, connect your provider and pick a model (the app's model picker, or `/connect`).
Then run your **first audit, crawl-only**, in the session:

```text
Run a crawl-only SEO audit of https://your-site.com/ using `python3 scripts/dseo`. Prioritize the fixes and mark Search Console data as unavailable.
```

You should get the full report: headline score, scorecard, findings table, prioritised plan,
data sources, and one next command. The crawl half needs no credentials — **you do not have to
wait for Google Cloud access to get started.**

---

## Step 5 — Read the slash command instead of the prompt

The pack ships the audit as a command. In the app's composer, type `/seo` and you should see
`project-audit`, `audit`, `reporting`, `keywords`, `schema` and the rest.

```text
/seo/project-audit https://your-site.com/ sc-domain:https://your-site.com/ "last 28 days" "previous 28 days"
```

| Argument | Example | Notes |
|----------|---------|-------|
| url | `https://your-site.com/` | the site to crawl |
| property | `sc-domain:https://your-site.com/` | exactly as GSC shows it in Settings — `sc-domain:` for a domain property, `URL-prefix:` for a URL-prefix property |
| window | `"last 28 days"` | state it; a percentage without a window is not a finding |
| comparison | `"previous 28 days"` | the base for every delta |

> **GSC lags 2–3 days.** End the current window at least three days ago, or the tail is empty.

Plain language works too — the skills activate on their description:

> "Run a full SEO project audit for https://your-site.com/ using my Search Console property
> sc-domain:https://your-site.com/ over the last 28 days versus the previous 28 days."

---

## Step 6 — Optional: add live Search Console data

### 6.1 · Create the service account (browser)

1. [Google Cloud Console](https://console.cloud.google.com) → create a project (or pick one).
2. **APIs & Services → Library** → search **"Search Console API"** → **Enable**.
3. **IAM & Admin → Service Accounts → Create service account** → name it e.g. `gsc-audit` →
   **Create and continue** → **Done**. Copy the service account email
   (`gsc-audit@YOUR-PROJECT.iam.gserviceaccount.com`).
4. **Service account → Keys → Add key → Create new key → JSON** → save it as
   `~/gsc-service-account.json` — **outside your project**.

### 6.2 · Give it access to the property (browser)

[Search Console](https://search.google.com/search-console) → **Settings → Users and permissions →
Add user** → add that email with **Full** permission.

*Without this step every call returns 403 even though the server connects.*

Keep the key out of git:

```bash
printf '%s\n' "$HOME/gsc-service-account.json" >> .gitignore
```

### 6.3 · Add the MCP server

**In the app** — **Extensions → MCP servers → Add** — a local (stdio) server with the same three
values the CLI takes. The panel also tells you the current state: an empty list means no server
has been added yet, and a red/errored entry means it failed to start.

| Field | Value |
|-------|-------|
| Name | `search-console` |
| Type | local / stdio |
| Command | `npx -y mcp-server-gsc` |
| Environment | `GOOGLE_APPLICATION_CREDENTIALS=/Users/you/gsc-service-account.json` |

**Or from the shell** (writes the same config file):

```bash
opencode mcp add search-console --env GOOGLE_APPLICATION_CREDENTIALS="$HOME/gsc-service-account.json" -- npx -y mcp-server-gsc
opencode mcp list
```

> **Use the absolute path, not a variable reference.** The shell form writes the *expanded* path
> into the config, so it works when the app is launched from the Dock — where `~/.zshrc` is never
> read. Do not replace it with `{env:GOOGLE_APPLICATION_CREDENTIALS}`: that reintroduces the
> dependency on a shell that a Dock launch does not have.
>
> If `npx` is not found, the app's PATH does not include your Node install — macOS builds the
> GUI PATH from `/etc/paths` and `/etc/paths.d/*`. Use the absolute path to `npx` in the command
> field instead.

### 6.4 · Verify and run

In the app's **Extensions → MCP servers** panel the server should read **connected**. Then:

```text
/seo/project-audit https://your-site.com/ sc-domain:https://your-site.com/ "last 28 days" "previous 28 days"
```

---

## Step 7 — What comes back

Per the pack's response contract, in this order:

1. **Headline** — audit score + the search-side verdict, each tagged with its evidence class
   (`deterministic` / `heuristic` / `live` / `advisory`). Never the number alone.
2. **Scorecard** — crawl categories (technical / schema / citability) and the GSC deltas, kept
   **separate**. The deterministic score never absorbs a live metric.
3. **Findings table** — finding → evidence class → affected URLs/queries → fix → effort → how to verify.
4. **Prioritised plan** — ordered by impact ÷ effort: indexing blockers → CTR/snippet fixes at
   position ≤ 5 → striking-distance pushes → cannibalisation consolidation → authority.
5. **Data sources** — which tools answered, and exactly what was `NOT AVAILABLE`.
6. **One next command** — the drill-down for the single biggest finding.

Anything unavailable is printed as `⚠️ NOT AVAILABLE — <reason>`. Nothing is estimated.

---

## Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| `dseo: command not found` | the toolkit is not on PATH | call `python3 scripts/dseo …` from the project root, or symlink `scripts/dseo` into a PATH directory |
| `scripts/scripts` appeared | the pack was copied with `cp -r` into an existing `scripts/` | delete `scripts/scripts`, re-run the Step 2 rsync line |
| `/seo` shows nothing | the app has not opened this folder as a project | menu **Open Project** → pick the folder → **Reload configuration** → new session |
| `/seo` shows nothing even after that | the command ports are not in the project | re-run the `.opencode/commands/seo/` rsync line, then **Reload configuration** again |
| Extensions → MCP servers is empty | no MCP server has been added | add `search-console` (Step 6.3) |
| Audit says `⚠️ NOT AVAILABLE — configure Search Console` | the MCP server is not connected | Extensions → MCP servers → check the state; confirm the key path exists |
| MCP connects, every call 403s | the service account email is not a user on the GSC property | Search Console → Settings → Users and permissions → add it |
| The server will not start (`npx` not found) | the app's PATH lacks your Node install | put the absolute path to `npx` in the command field |
| `cannibalisation NOT AVAILABLE` | the export carries queries but no pages | export the Bulk file (both dimensions) or use the live MCP path |
| The crawl returns 0 pages | the site blocks the bot, or it is not public | check `robots.txt`; for staging add `--allow-private` |
| The agent never calls the GSC tool | it cannot map the logical id | ask for `search-console_get_search_analytics` explicitly; confirm the server name |
| Scores changed between two runs | the site changed, or the evidence is stale | the envelope carries `evidence.stamp` — the headline must say so when it is not `CURRENT` |

---

## The commands, for reference

```bash
python3 scripts/dseo audit <url> --json               # crawl + score (technical, schema, citability)
python3 scripts/dseo report <url> --out AUDIT.md      # audit + markdown report
python3 scripts/dseo technical <url> --json           # one page, technical signals
python3 scripts/dseo schema <url> --json              # JSON-LD validity + entity
python3 scripts/dseo robots <url> --json              # AI-crawler access, sitemaps
python3 scripts/dseo llmstxt <url> --json             # llms.txt analysis
python3 scripts/dseo cannibalize gsc-rows.json        # queries splitting across pages
python3 scripts/dseo gsc-import gsc-export.csv --window "last 28 days" --compare gsc-prev.csv
python3 scripts/dseo doctor                            # environment check
```

Useful flags: `--max-pages 20` (smaller crawl), `--rate 1.0` (slower, politer),
`--allow-private` (localhost / staging).

---

## Reference

- Harness matrix (every app, paths and transports): [`harness-setup.md`](harness-setup.md)
- The desktop app in detail: [harness-setup.md §3d](harness-setup.md#3d-the-opencode-desktop-app)
- Machine-readable harness registry: [`../doddle-core/registry/harnesses.json`](../doddle-core/registry/harnesses.json)
- Pack README and toolkit reference: [`../doddle-seo-geo-skills/README.md`](../doddle-seo-geo-skills/README.md)
