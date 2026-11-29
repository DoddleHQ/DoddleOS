# Full SEO project audit in opencode — step by step

> Copy-pasteable setup for a **real project** (not the DoddleOS repo): install the SEO/GEO pack,
> wire Search Console, run `dseo` against your site, and get one prioritised action list.
> Verified November 2026 against opencode's MCP + commands docs.

The audit has two halves and **both must be there**:

| Half | Source | If it is missing |
|------|--------|------------------|
| **Measured crawl** — indexability, schema, citability, technical | `dseo` (local Python, deterministic) | nothing — it always works with a shell |
| **Search layer** — clicks, impressions, CTR, position, winners/losers | Search Console (live MCP) or a GSC export | the audit is crawl-only and says so in its headline |

---

## Before you start

- [ ] Python **3.9+** (`python3 --version`)
- [ ] Node **18+** with `npx` (only for the Search Console MCP server)
- [ ] Your site is publicly crawlable (staging? `dseo` has `--allow-private`)
- [ ] A Google Search Console property for that site
- [ ] Your opencode project directory

---

## Step 1 — Install the pack into your project

opencode reads `.claude/skills/` **directly**, so the skills land there with no conversion.

```bash
cd /path/to/your-project

# Point this at your DoddleOS checkout (or clone it once)
DODDLE=/path/to/DoddleOS/Skills        # <- your path
PACK="$DODDLE/doddle-seo-geo-skills"

mkdir -p .claude/skills .claude/agents .opencode/commands

# 32 skills + 5 agents (`.claude/skills/` ends up with 33 folders: the 32 skills plus the
# shared `common/` reference folder)
cp -r "$PACK"/.claude/skills/* .claude/skills/
cp -r "$PACK"/.claude/agents/* .claude/agents/

# The dseo toolkit at the project root — the skills call `python3 scripts/dseo …`
cp -r "$PACK"/scripts ./scripts

# The slash-command ports (generated upstream; /seo/project-audit lives here)
cp -r "$DODDLE"/.opencode/commands/seo .opencode/commands/
```

**Check it:**

```bash
ls .claude/skills | wc -l          # 33 → 32 skills + common/
python3 scripts/dseo version       # toolkit / scoring / data versions + python
python3 scripts/dseo doctor        # environment check → "ok": true
```

```
$ python3 scripts/dseo doctor
{
  "ok": true,
  "command": "doctor",
  "checks": [ { "name": "python", "ok": true, "detail": "3.9.6" },
              { "name": "toolkit_import", "ok": true, "detail": "0.3.0" },
              { "name": "stdout_tty", "ok": true, "detail": "False" } ]
}
```

> **Optional — put `dseo` on PATH** so the agent can call `dseo audit …` directly instead of
> `python3 scripts/dseo …`:
>
> ```bash
> mkdir -p ~/.local/bin
> ln -sf "$PWD/scripts/dseo" ~/.local/bin/dseo
> echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc   # macOS; ~/.bashrc on Linux
> ```

---

## Step 2 — Search Console access (pick one)

### 2A · Live via MCP (recommended — gives you every check)

1. **[Google Cloud Console](https://console.cloud.google.com)** → create a project (or pick one).
2. **APIs & Services → Library** → search **"Search Console API"** → **Enable**.
3. **IAM & Admin → Service Accounts → Create service account** → name it e.g. `gsc-audit` →
   **Create and continue** → **Done**. Copy the service account email
   (`gsc-audit@YOUR-PROJECT.iam.gserviceaccount.com`).
4. **Service account → Keys → Add key → Create new key → JSON** → save it as
   `~/gsc-service-account.json`.
5. **[Search Console](https://search.google.com/search-console) → Settings → Users and
   permissions → Add user** → add the service account email with **Full** permission.
   *Without this step every call returns 403, even though the server connects.*
6. Point the environment at the key:

```bash
export GOOGLE_APPLICATION_CREDENTIALS="$HOME/gsc-service-account.json"
```

Keep that JSON out of git: `echo "$HOME/gsc-service-account.json" >> .gitignore`.

### 2B · No GSC access — export the data instead

Search Console → **Performance → Export → CSV/XLSX** → save into the project as
`gsc-export.csv` (and the previous period as `gsc-prev.csv`).

The audit then runs `dseo gsc-import gsc-export.csv --window "last 28 days" --compare gsc-prev.csv`,
which computes the same four checks deterministically.

> **One dimension per export.** A *Queries* export has no page, so **cannibalisation is
> `NOT AVAILABLE`** (`page_dimension` in `completeness.missing`). A *Pages* export has no query.
> For the full picture export the **Bulk** data (`data.csv`, queries *and* pages) or use 2A.

---

## Step 3 — Tell opencode about the MCP server

### Option 1 — the CLI (writes `opencode.json` in the project)

```bash
opencode mcp add search-console \
  --env GOOGLE_APPLICATION_CREDENTIALS="$GOOGLE_APPLICATION_CREDENTIALS" \
  -- npx -y mcp-server-gsc

opencode mcp list
```

Add `--global` to make it available in every project.

### Option 2 — hand-written `opencode.json`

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
  `environment` — `"/Users/you/gsc-service-account.json"` works with no env var at all.
- **The server name becomes the tool prefix.** `search-console` + `get_search_analytics` →
  `search-console_get_search_analytics` (opencode names MCP tools `<server>_<tool>`). Under the
  default Code Mode the agent sees them as `tools.search-console.get_search_analytics(...)`.
  Keep the server name short — it is also the prefix on every tool name.

---

## Step 4 — Verify before the audit (2 minutes)

```bash
python3 scripts/dseo doctor                 # toolkit ok
opencode mcp list                            # search-console  connected
python3 scripts/dseo score https://your-site.com --json | head -40
```

In the opencode TUI:

- `/mcps` → the server should be **connected**
- type `/seo` → the command palette should list `/seo/project-audit`, `/seo/audit`, `/seo/reporting`
- `/seo-audit` may also appear (opencode merges skills into the command registry); `@seo-audit`
  forces the skill

---

## Step 5 — Run the audit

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

**Plain language works too** — ask for it and opencode activates the skill by description:

> "Run a full SEO project audit for https://your-site.com using my Search Console property
> sc-domain:https://your-site.com over the last 28 days versus the previous 28 days."

**Crawl-only variant** (no GSC, still useful):

```bash
python3 scripts/dseo audit https://your-site.com --json
python3 scripts/dseo report https://your-site.com --out SEO-AUDIT.md   # markdown report
```

---

## Step 6 — What comes back

Per the response contract in the pack, in this order:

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
| `dseo: command not found` | the toolkit is not on PATH | call `python3 scripts/dseo …` from the project root, or symlink it (Step 1) |
| Audit says `⚠️ NOT AVAILABLE — configure Search Console` | the MCP server is not connected | `opencode mcp list`; `/mcps` in the TUI; check `GOOGLE_APPLICATION_CREDENTIALS` is exported **in the shell that launched opencode** |
| MCP connects, every call 403s | the service account email is not a user on the GSC property | Search Console → Settings → Users and permissions → add it |
| `mcp-server-gsc` fails to start | `npx` cannot reach the registry | `npx -y mcp-server-gsc --help` in a terminal; check Node version |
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
