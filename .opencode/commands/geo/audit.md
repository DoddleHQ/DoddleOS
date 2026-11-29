---
description: Audit how well a site is discovered, understood and cited by AI engines
---

## Language & Quality Standards

**CRITICAL**: Respond in the same language the user is using. If Vietnamese, respond in Vietnamese. If Spanish, respond in Spanish.

**Standards**: Token efficiency, sacrifice grammar for concision, list unresolved questions at end.

**Skills**: Activate `geo-audit` (id `doddle.seo.geo-audit`) — agent `geo-specialist`.

**Toolkit**: `dseo audit <url>` — whole-site GEO score, category breakdown and ranked fixes.

## Workflow

1. **Run** `dseo audit <url> --json` and read the envelope: `scores.composite`, `completeness.categories`, `findings[]`, `evidence.stamp`.
2. **Report** the composite score with its tier, then the category breakdown (technical, schema, citability).
3. **Sequence** the fixes from `findings[]` — highest severity and cheapest effort first.

## Output

Headline score + verdict · category table · ranked findings with the fix for each · sources used or NOT AVAILABLE.

Expected arguments: url-or-domain

Arguments supplied: $ARGUMENTS
