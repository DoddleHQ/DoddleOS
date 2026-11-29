---
description: Measure AI mention and citation rates against competitors from recorded answers
---

## Language & Quality Standards

**CRITICAL**: Respond in the same language the user is using. If Vietnamese, respond in Vietnamese. If Spanish, respond in Spanish.

**Standards**: Token efficiency, sacrifice grammar for concision, list unresolved questions at end.

**Skills**: Activate `geo-visibility` (id `doddle.seo.geo-visibility`) — agent `geo-specialist`.

**Toolkit**: `dseo visibility <file> [--brand --site --competitors]` — mention/citation rates, per-engine breakdown, competitor gaps.

## Workflow

1. **Run** `dseo visibility <file> --json` and read `metrics`, `engines`, and the competitor gap rows.
2. **Report** the mention rate and citation rate for the brand, then the per-engine split.
3. **Name** the competitor gap with the largest delta and the surface where it appears.

## Output

Headline rates + verdict · per-engine table · competitor gap list · what was not measured.

Expected arguments: answers-file

Arguments supplied: $ARGUMENTS
