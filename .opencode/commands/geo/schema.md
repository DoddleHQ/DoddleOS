---
description: Design entity markup (Organization, sameAs, Article) so AI engines can resolve the brand
---

## Language & Quality Standards

**CRITICAL**: Respond in the same language the user is using. If Vietnamese, respond in Vietnamese. If Spanish, respond in Spanish.

**Standards**: Token efficiency, sacrifice grammar for concision, list unresolved questions at end.

**Skills**: Activate `geo-schema` (id `doddle.seo.geo-schema`) — agent `schema-architect`.

**Toolkit**: `dseo schema <url>` — parse live JSON-LD types, sameAs links, validation errors and warnings.

## Workflow

1. **Run** `dseo schema <url> --json` and read the parsed types, `sameAs` set and errors.
2. **Report** what is resolvable today and what an engine still cannot tie back to the brand.
3. **Propose** the minimal entity markup to add, with placement.

## Output

Headline entity-readiness verdict · parsed types / sameAs table · errors · the markup to add.

Expected arguments: url-or-brand

Arguments supplied: $ARGUMENTS
