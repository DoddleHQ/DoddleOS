# Full SEO project audit in opencode — step by step

> Install the SEO/GEO pack into **your** project, wire Search Console, run the deterministic
> crawl, and get one prioritised action list. Verified November 2026 against opencode's MCP and
> commands docs.
>
> Every block below is **paste-ready** and runs from your project directory. No placeholder
> paths — the only paths involved are your project and one clone you make once.

The audit has two halves, and only one of them needs credentials:

| Half | Source | If it is missing |
|------|--------|------------------|
| **Measured crawl** — indexability, schema, citability, technical | `dseo` (local Python, deterministic) | nothing — it always works with a shell |
| **Search layer** — clicks, impressions, CTR, position, winners/losers | Search Console (live MCP) or a GSC export | the audit is crawl-only and says so in its headline |

> **zsh note.** zsh has `interactive_comments` **off** by default, so a `#` line in an
> interactive shell is executed as a command (`zsh: command not found: #`). Every block in this
> guide is therefore comment-free — paste them exactly as written. If you want `#` comments back
> in your shell, add `setopt interactive_comments` to `~/.zshrc` — see
> [harness-setup.md §3c](harness-setup.md#3c-configure-your-shell-zsh--bash).

---

## Step 0 — Open Terminal in your project

Open Terminal, change into the project you want to audit, and confirm where you are:

```bash
pwd
```

`pwd` must print your project directory. Every command below is relative to that directory.

---

## Step 1 — Fetch DoddleOS once

```bash
test -d "$HOME/.doddleos/.git" || git clone --depth 1 https://github.com/DoddleHQ/DoddleOS.git "$HOME/.doddleos"
```

Re-running it is harmless — the clone is skipped when it already exists.

The clone root **is** the pack layout: `doddle-seo-geo-skills/`, `.opencode/`, `docs/`, and so on
sit directly inside it — there is no extra `Skills/` level.

---

## Step 2 — Merge the pack into your project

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

**`--ignore-existing` means nothing you already have is overwritten.** Existing files stay as they
are; to take a newer version of one, delete it and re-run the line.

> No `rsync`? The equivalent is `cp -Rn <source>/. <destination>/`. macOS's `cp` exits 1 when it
> skips an existing file — harmless, but noisy.

---

## Step 3 — Smoke test

```bash
test -f .opencode/commands/seo/project-audit.md && echo "command port: ok"
python3 scripts/dseo doctor >/dev/null && echo "toolkit: ok"
```

Two checks, and they are the only two that matter:

- **the command port exists** — the `/seo/project-audit` workflow is in place;
- **`dseo doctor` exits 0** — the toolkit imports, the interpreter is new enough, and the scripts
  landed where the skills expect them. (It exits 1 if any check fails.)

A skill *count* proves nothing here: a project that already has its own skills will have a
different number every time, and the count says nothing about whether the audit can run.

Full toolkit output:

```bash
python3 scripts/dseo doctor
```

```
{
  "ok": true,
  "command": "doctor",
  "checks": [ { "name": "python", "ok": true, "detail": "3.9.6" },
              { "name": "toolkit_import", "ok": true, "detail": "0.3.0" },
              { "name": "stdout_tty", "ok": true, "detail": "False" } ]
}
```

---

## Step 4 — Search Console access (pick one)

### 4A · Live via MCP — gives you every check

1. [Google Cloud Console](https://console.cloud.google.com) → create a project (or pick one).
2. **APIs & Services → Library** → search **"Search Console API"** → **Enable**.
3. **IAM & Admin → Service Accounts → Create service account** → name it e.g. `gsc-audit` →
   **Create and continue** → **Done**. Copy the service account email
   (`gsc-audit@YOUR-PROJECT.iam.gserviceaccount.com`).
4. **Service account → Keys → Add key → Create new key → JSON** → save it as
   `~/gsc-service-account.json`.
5. [Search Console](https://search.google.com/search-console) → **Settings → Users and
   permissions → Add user** → add that email with **Full** permission.
   *Without this step every call returns 403 even though the server connects.*
6. Point the environment at the key:

```bash
export GOOGLE_APPLICATION_CREDENTIALS="$HOME/gsc-service-account.json"
```

That export dies with the shell. To make it permanent, or to skip the shell entirely and put the
key path straight in `opencode.json`, see
[harness-setup.md §3c](harness-setup.md#3c-configure-your-shell-zsh--bash).

Keep the key out of git: `printf '%s\n' "$HOME/gsc-service-account.json" >> .gitignore`.

### 4B · No GSC access — export the data instead

Search Console → **Performance → Export → CSV/XLSX** → save into the project as
`gsc-export.csv`, and the previous period as `gsc-prev.csv`.

The audit then runs
`python3 scripts/dseo gsc-import gsc-export.csv --window "last 28 days" --compare gsc-prev.csv`,
which computes the same four checks deterministically.

> **One dimension per export.** A *Queries* export has no page, so **cannibalisation is
> `NOT AVAILABLE`** (`page_dimension` in `completeness.missing`). A *Pages* export has no query.
> For the full picture export the **Bulk** data (`data.csv` — queries *and* pages) or use 4A.

---

## Step 5 — Tell opencode about the MCP server

### The CLI (writes `opencode.json` in the project)

```bash
opencode mcp add search-console --env GOOGLE_APPLICATION_CREDENTIALS="$GOOGLE_APPLICATION_CREDENTIALS" -- npx -y mcp-server-gsc
opencode mcp list
```

Add `--global` to make it available in every project.

### Or hand-written `opencode.json`

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "servers": {
      "search-console": {
        "type": "local",
        "command": ["npx", "-y", "mcp-server-gsc"],
        "environment": {
          "GOOGLE_APPLICATION_CREDENTIALS": "{env:GOOGLE_APPLICATION_CREDENTIALS}"
        }
      }
    }
  }
}
```

Two rules that bite:

- **`{env:NAME}` is opencode's substitution syntax. `$NAME` is NOT expanded in JSON strings.**
  Either export the variable before you launch opencode, or paste the absolute path into
  `environment` — `"/Users/you/gsc-service-account.json"` works with no env var at all, and is
  the more reliable of the two when opencode is launched from the Dock rather than a terminal.
- **The server name becomes the tool prefix.** `search-console` + `get_search_analytics` →
  `search-console_get_search_analytics` (opencode names MCP tools `<server>_<tool>`). Under the
  default Code Mode the agent sees them as `tools.search-console.get_search_analytics(...)`.
  Keep the server name short — it prefixes every tool.

---

## Step 6 — Verify in opencode

> **Using the opencode desktop app?** It is a client of the same OpenCode 2 server, so Steps 1–3
> and 5–7 are identical — but the app is **V2 only** (your CLI may still be v1), and a
> Dock-launched app reads neither `~/.zshrc` nor `~/.zprofile`. See
> [harness-setup.md §3d](harness-setup.md#3d-the-opencode-desktop-app) before you run
> `opencode mcp add` — v1 writes a config shape V2 ignores.


Start opencode in the project, then:

- `/mcps` → the server should be **connected**
- type `/seo` → the palette should list `/seo/project-audit`, `/seo/audit`, `/seo/reporting`
- `/seo-audit` may also appear (opencode merges skills into the command registry); `@seo-audit`
  forces the skill

---

## Step 7 — Run the audit

```text
/seo/project-audit https://your-site.com sc-domain:https://your-site.com "last 28 days" "previous 28 days"
```

The command takes **url, property, window** (and a comparison basis):

| Argument | Example | Notes |
|----------|---------|-------|
| url | `https://your-site.com` | the site to crawl |
| property | `sc-domain:https://your-site.com` | exactly as GSC shows it in Settings — `sc-domain:` for a domain property, `URL-prefix:` for a URL-prefix property |
| window | `"last 28 days"` | state it; a percentage without a window is not a finding |
| comparison | `"previous 28 days"` | the base for every delta |

> **GSC lags 2–3 days.** End the current window at least three days ago, or the tail is empty.

**Plain language works too** — opencode activates the skill by its description:

> "Run a full SEO project audit for https://your-site.com using my Search Console property
> sc-domain:https://your-site.com over the last 28 days versus the previous 28 days."

**Crawl-only variant** (no GSC, still useful):

```bash
python3 scripts/dseo audit https://your-site.com --json
python3 scripts/dseo report https://your-site.com --out SEO-AUDIT.md
```

---

## Step 8 — What comes back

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
| `dseo: command not found` | the toolkit is not on PATH | call `python3 scripts/dseo …` from the project root, or symlink `scripts/dseo` into `~/.local/bin` |
| `scripts/scripts` appeared | the pack was copied with `cp -r` into an existing `scripts/` | delete `scripts/scripts`, re-run the Step 2 rsync line |
| Audit says `⚠️ NOT AVAILABLE — configure Search Console` | the MCP server is not connected | `opencode mcp list`; `/mcps` in the TUI; check `GOOGLE_APPLICATION_CREDENTIALS` is exported **in the shell that launched opencode** — see [harness-setup.md §3c](harness-setup.md#3c-configure-your-shell-zsh--bash) |
| MCP connects, every call 403s | the service account email is not a user on the GSC property | Search Console → Settings → Users and permissions → add it |
| `mcp-server-gsc` fails to start | `npx` cannot reach the registry | `npx -y mcp-server-gsc --help` in a terminal; check the Node version |
| `cannibalisation NOT AVAILABLE` | the export carries queries but no pages | export the Bulk file (both dimensions) or use the live MCP path |
| The crawl returns 0 pages | the site blocks the bot, or it is not public | check `robots.txt`; for staging add `--allow-private` |
| The agent never calls the GSC tool | it cannot map the logical id | ask for `search-console_get_search_analytics` explicitly; confirm the server name in `opencode.json` |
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
- Machine-readable harness registry: [`../doddle-core/registry/harnesses.json`](../doddle-core/registry/harnesses.json)
- Pack README and toolkit reference: [`../doddle-seo-geo-skills/README.md`](../doddle-seo-geo-skills/README.md)
