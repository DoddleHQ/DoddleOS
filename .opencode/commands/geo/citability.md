---
description: Score one page for how quotable it is in AI answers
---

## Language & Quality Standards

**CRITICAL**: Respond in the same language the user is using. If Vietnamese, respond in Vietnamese. If Spanish, respond in Spanish.

**Standards**: Token efficiency, sacrifice grammar for concision, list unresolved questions at end.

**Skills**: Activate `geo-citability` (id `doddle.seo.geo-citability`) — agent `geo-specialist`.

**Toolkit**: `dseo citability <url>` — the 7 citability signals behind the score.

## Workflow

1. **Run** `dseo citability <url> --json` and read the seven signals plus `scores.composite`.
2. **Report** the weakest signals first — that is where the rewrite effort goes.
3. **Give** a concrete rewrite instruction per failing signal.

## Output

Headline citability score · the 7 signals as a table · per-signal rewrite instructions.

Expected arguments: url

Arguments supplied: $ARGUMENTS
