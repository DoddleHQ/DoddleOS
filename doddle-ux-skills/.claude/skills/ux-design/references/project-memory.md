# Project Memory, Charts and Follow-Up Visits

Use project memory when the user wants repeated UX reviews, treatment work, waivers, or before/after comparison. The DoddleOS-native location is:

```text
.ux-design/
├── chart.md
└── visits/
```

This is project state, not skill content. Do not create it during a one-off review unless the user asks.

## Chart template

Create `.ux-design/chart.md` with only facts supplied by the user, found in code, or explicitly marked as assumptions.

```markdown
# UX Chart — <Product / Project>

## Product
- What it does:
- Primary users:
- Main surface: marketing web / SaaS / ecommerce / iOS / Android / cross-platform
- Stack/framework:

## Top tasks
1. <task> — success signal:
2. <task> — success signal:
3. <task> — success signal:

## Users and context
- Device/context:
- Accessibility requirements:
- Languages/RTL:
- Density preference:

## Brand
- Brand color(s):
- Typeface(s):
- Required logo/voice constraints:
- Signature elements to preserve:

## Accepted waivers
| Tell/rule | Location | Reason | Date |
|---|---|---|---|

## Off limits
- Controls, URLs, flows, copy, or integrations that must not change without approval:

## Detector
- Tool: unslop-anything@<pinned version> / manual / other
- Platform override: web / mobile / universal / auto
- Ignored rules:
- Ignored paths:

## Visits
- Reports are stored in `.ux-design/visits/`.
- Follow-up uses the latest matching scope.
```

## Waivers

A waiver is not “I like it.” It records a defensible reason:

- documented brand system;
- platform convention;
- accessibility requirement;
- legal/regulatory label;
- user-tested decision;
- temporary migration state with an owner/date.

Report waived findings separately:

```text
Waived: <rule/tell> at <location> — kept because <reason>; recorded in chart.
```

Do not add waivers silently.

## Visit report naming

Save reports as:

```text
.ux-design/visits/YYYY-MM-DD-HHMM-<scope-slug>.md
```

Examples:

```text
2027-01-01-1430-checkout.md
2027-01-01-1505-home-mobile.md
```

If the file exists, append `-2`, `-3`, etc. Do not overwrite prior visits. Scope slugs should not end in a number because follow-up parsing may confuse it with a counter.

## Visit report contents

Each visit should include:

- timestamp and scope;
- stack/platform;
- evidence sources;
- scorecard if scored;
- Critical/High/Medium/Low findings;
- Ask-first items;
- Waived items;
- Worth keeping;
- Not checked;
- detector summary if used;
- changed files after treatment;
- rewritten copy list.

## Follow-up workflow

1. Find the newest visit whose scope matches the requested screen/flow.
2. Read its findings and scores.
3. Re-review the same scope with the same evidence method where possible.
4. For each prior finding, mark:
   - **Fixed** — verified in code/running UI;
   - **Partially fixed** — root issue reduced but not complete;
   - **Still present** — same issue remains;
   - **Waived** — accepted with chart reason;
   - **Changed scope** — screen/flow no longer exists or moved.
5. Add new findings separately.
6. Compare score dimensions:

```text
Task path 2 -> 3
Truth 3 -> 4
Native fit 2 -> 3
States 1 -> 3
Access 2 -> 3
Specificity 2 -> 3
Total 12/24 -> 19/24
```

Do not claim improvement without checking the current artifact. A code-only follow-up remains code-inspection evidence.

## Compatibility with `.unslop-anything`

If the project already uses `unslop-anything`, it may contain:

```text
.unslop-anything/chart.md
.unslop-anything/visits/
.unslop-anything/wiring.json
```

You may read these for context and cite their history. Do not move, rename, or delete them unless the user explicitly asks to migrate. If migrating, copy rather than move first, preserve filenames/timestamps where possible, and merge waivers without losing entries.

## Detector config

The upstream detector reads `.unslop-anything/config.json`:

```json
{
  "ignoreRules": ["status-dot"],
  "ignorePaths": ["src/legacy/"]
}
```

For DoddleOS projects, record the same decisions in `.ux-design/chart.md` even if the upstream config remains the machine-readable source for the external detector.
