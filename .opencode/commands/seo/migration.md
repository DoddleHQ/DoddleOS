---
description: Plan and verify a site migration — redirect map, canonical/robots changes, post-launch checks
---

## Language & Quality Standards

**CRITICAL**: Respond in the same language the user is using. If Vietnamese, respond in Vietnamese. If Spanish, respond in Spanish.

**Standards**: Token efficiency, sacrifice grammar for concision, list unresolved questions at end.

**Skills**: Activate `seo-migration` (id `doddle.seo.seo-migration`) — agent `technical-auditor`.

**Toolkit**: `dseo technical` / `dseo audit` before and after — the before/after envelopes are the evidence.

## Workflow

1. **Baseline** the old site: `dseo audit <old-url> --json` (or `dseo technical` for a single page).
2. **Plan** the 1:1 redirect map, canonical and robots changes from the baseline.
3. **Verify** after cutover with the same command and diff the envelopes — report the delta, not a fresh number.

## Output

Before/after score and delta · redirect map with 1:1 coverage · canonical/robots changes · monitoring checklist.

Expected arguments: old-url new-url

Arguments supplied: $ARGUMENTS
