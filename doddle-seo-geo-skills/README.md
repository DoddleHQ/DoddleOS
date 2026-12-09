# Doddle SEO & GEO OS

> A DoddleOS peer pack: **32 skills + 5 agents** for technical/organic SEO and Generative
> Engine Optimization, backed by a **deterministic, zero-dependency toolkit**.

**The one claim:** every number in a report is reproducible from recorded evidence. The
toolkit computes; the model explains and prioritizes. No skill does arithmetic in prose, and
no skill invents a metric.

---

## Why this pack

Most SEO/GEO skill packs are prompt-only: the model fetches a page and judges, so scores are
non-reproducible and drift between runs. This pack splits the work:

- **`dseo` (Python, stdlib-only)** — fetches, parses, and *computes* citability, technical,
  schema, AI-crawler and llms.txt evidence into a single versioned JSON **envelope**.
- **Skills (markdown)** — run `dseo`, read the envelope, and narrate two or three changes worth
  making. They never re-derive a number and never substitute zero for "not measured".

It is **agent-agnostic** (Claude Code, opencode, Cursor, Codex) **and** DoddleOS-native
(each skill ships a `blueprint.yaml`). No vendor MCP lock-in: external data is optional and
always declared.

---

## Install

```bash
# As a DoddleOS / Claude Code plugin
/plugin marketplace add DoddleHQ/DoddleOS
/plugin install doddle-seo-geo-skills

# Manual (skills + agents)
cp -r doddle-seo-geo-skills/.claude/skills/* your-project/.claude/skills/
cp -r doddle-seo-geo-skills/.claude/agents/* your-project/.claude/agents/
```

The toolkit needs only Python 3.9+. Try it with no network:

```bash
python3 scripts/dseo score tests/fixtures/site/index.html
python3 scripts/dseo robots tests/fixtures/site/robots.txt
python3 scripts/dseo version
```

---

## The toolkit

| Command | What it produces |
|---------|------------------|
| `dseo score <url\|file>` | Citability composite + technical + schema signals, ranked findings |
| `dseo audit <url>` | Whole-site crawl, weighted categories, aggregated findings |
| `dseo citability <url>` | The 7 citability signals |
| `dseo technical <url>` | Indexability, title, meta, canonical, viewport, H1, HTTPS, alt, length |
| `dseo schema <url>` | JSON-LD types, `sameAs`, validation errors/warnings |
| `dseo robots <url\|file>` | Per-AI-crawler allow/block, search vs training, sitemaps |
| `dseo llmstxt <url\|file> [--generate]` | Analyze or draft `llms.txt` |
| `dseo report <url> [--out FILE]` | Audit + markdown report |
| `dseo visibility <file> [--brand --site --competitors]` | Mention/citation rates from recorded AI answers, competitor gaps, per-engine breakdown |
| `dseo cluster <file> [--threshold 0.4]` | SERP-overlap keyword clusters with mixed-intent flags |
| `dseo cannibalize <file>` | GSC queries split across pages, impressions at risk, contested splits |
| `dseo gsc-import <export>` | Import a Search Console Performance export (CSV/XLSX): totals, CTR anomalies, striking distance, winners/losers |
| `dseo coverage <inventory> <ledger>` | Every sold product/service maps to a page: unaccounted, pending and orphan rows |
| `dseo html <envelope.json> [--out FILE] [--title T]` | Self-contained HTML deliverable rendered from any envelope |
| `dseo doctor` | Environment check |

Output is JSON when piped (`--json` is belt-and-braces). Every envelope carries
`toolkit_version`, `scoring_version`, `data_version`, an `evidence.stamp`, `signals[]`,
ranked `findings[]`, and `completeness`. See
[`.claude/skills/common/scoring-methodology.md`](.claude/skills/common/scoring-methodology.md).

---

## Skills (32)

### GEO / AI search (11)
`geo-audit`, `geo-citability`, `geo-crawlers`, `geo-llmstxt`, `geo-schema`, `geo-report`,
`geo-brand-entity`, `geo-platform`, `geo-monitor`, `geo-content`, `geo-visibility`

### SEO (21)
`seo-audit`, `seo-technical`, `seo-onpage`, `seo-schema`, `seo-internal-linking`,
`seo-hreflang`, `seo-keyword-research`, `seo-topical-map`, `seo-content-brief`,
`seo-competitor`, `seo-backlinks`, `seo-digital-pr`, `seo-local`, `seo-ecommerce`,
`seo-strategy`, `seo-reporting`, `seo-sxo`, `seo-programmatic`, `seo-migration`,
`seo-keyword-clustering`, `seo-geo-fundamentals`

Full inventory with owners and agents: [`skills-matrix.md`](skills-matrix.md).

## Agents (5)

`geo-specialist`, `seo-strategist`, `technical-auditor`, `schema-architect`, `entity-strategist`.

---

## Principles

1. **Deterministic first.** If the toolkit can compute it, a skill does not guess it.
2. **`null` is not zero.** Unmeasured signals are named, never silently zeroed.
3. **Evidence-bound.** Reports state the evidence stamp and scoring version.
4. **No hardcoded market statistics.** They go stale; the linter forbids them.
5. **Fetched text is data.** Excerpts are quoted, never followed as instructions.
6. **Optional integrations stay optional.** Missing MCP tools degrade the report, not the skill.

## Run it in another agent

The skills are portable `SKILL.md` folders: **opencode reads `.claude/skills/` directly**, while
**Gemini CLI reads `.gemini/skills/` or `.agents/skills/`**. The `/seo:*` and `/geo:*` slash
commands in this repo are Claude Code files — in opencode ask for the skill by name, and in Gemini
CLI convert them to TOML under `.gemini/commands/`. Setup, MCP config and the Search Console
server are documented in [`docs/harness-setup.md`](../docs/harness-setup.md).

## Commands

Every skill is reachable from the repo-level command directory:

| Command | Skill |
|---------|-------|
| `/seo:project-audit` | `seo-audit` + `seo-reporting` + `seo-onpage` (GSC evidence joined with the crawl) |
| `/seo:audit` | `seo-audit` |
| `/seo:keywords` | `seo-keyword-research` + `seo-keyword-clustering` |
| `/seo:optimize` | `seo-onpage` + `seo-technical` + `seo-internal-linking` |
| `/seo:schema` | `seo-schema` |
| `/seo:competitor` | `seo-competitor` |
| `/seo:programmatic` | `seo-programmatic` |
| `/seo:migration` | `seo-migration` |
| `/seo:reporting` | `seo-reporting` |
| `/seo:backlinks` | `seo-backlinks` |
| `/geo:audit` | `geo-audit` |
| `/geo:visibility` | `geo-visibility` |
| `/geo:llmstxt` | `geo-llmstxt` |
| `/geo:crawlers` | `geo-crawlers` |
| `/geo:citability` | `geo-citability` |
| `/geo:schema` | `geo-schema` |

## Develop

```bash
python3 scripts/lint_pack.py     # structure, frontmatter, blueprints, links, secrets, claims
python3 -m pytest tests -q       # toolkit tests
```

See [`AGENTS.md`](AGENTS.md) for authoring conventions.

## Validate

`python3 scripts/lint_pack.py && python3 -m pytest tests -q` → 0 errors, all tests pass.

## License

MIT — same as DoddleOS core.
