# Optional Unslop Detector Adapter

The optional adapter runs the upstream MIT-licensed [`unslop-anything`](https://github.com/erkamyaman/unslop-anything) detector through `npx` and converts its JSON output into the DoddleOS `ux-design` findings contract.

## What it provides

- Static code detection for common AI-generated/template UI and accessibility tells.
- Framework-aware rules for web and mobile source files.
- A normalized `ux-findings.json` file that passes `scripts/validate_findings.py`.

It does **not** inspect the running app, measure contrast from pixels, test screen readers, profile performance, or prove usability. Scanner hits are leads; verify them in context.

## Requirements

- Node.js 18+ and `npx`.
- Network access the first time the pinned package is fetched, unless it is already cached.
- A source directory containing supported UI files.

The adapter pins `unslop-anything@4.1.0` by default. Before upgrading the pin, review upstream release notes and the JSON schema.

## Run

From the skill directory or by absolute script path:

```bash
python3 scripts/detect_unslop.py src \
  --platform web \
  --out ux-detect-findings.json
```

Targets are one or more paths:

```bash
python3 scripts/detect_unslop.py src/components src/pages --platform web
```

Options:

- `--platform web|mobile|universal` — override framework/platform detection.
- `--out PATH` — normalized findings JSON; default `ux-detect-findings.json`.
- `--raw-out PATH` — also save the raw upstream JSON.
- `--version X.Y.Z` — override the pinned upstream version.
- `--no-run` — print the command that would run without executing it.

## Evidence handling

Normalized findings use:

```json
{
  "evidence_class": "deterministic",
  "evidence": "path/to/file.tsx:42\n<code snippet>",
  "verification": "Open the cited location and confirm in the running UI..."
}
```

The scanner result is deterministic for the pinned version, but the **UX verdict** remains advisory until the agent checks:

1. whether the code is actually rendered;
2. whether a brand/platform waiver applies;
3. whether runtime behavior changes the issue;
4. whether the suggested fix preserves routes, handlers, analytics, and business logic.

## If Node/npx is unavailable

Do not invent detector output. Either:

- install Node 18+, or
- perform the manual review in `ai-slop-tells.md` and mark detector status `NOT AVAILABLE — Node/npx not configured`.

## CI/SARIF alternative

For GitHub code scanning, use the upstream detector directly:

```bash
npx --yes unslop-anything@4.1.0 detect --sarif unslop.sarif src
```

The Doddle adapter is for agent reports and the local findings schema; upstream SARIF is for GitHub code scanning.

## Attribution

The detector is an external upstream tool distributed under the MIT License. DoddleOS does not vendor its detector code. Rule IDs and common tell names are referenced for compatibility and attribution; the DoddleOS review guidance is original prose adapted from the comparison.
