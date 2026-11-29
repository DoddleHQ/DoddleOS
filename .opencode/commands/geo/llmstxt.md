---
description: Validate or draft an llms.txt so AI engines can map a site key pages
---

## Language & Quality Standards

**CRITICAL**: Respond in the same language the user is using. If Vietnamese, respond in Vietnamese. If Spanish, respond in Spanish.

**Standards**: Token efficiency, sacrifice grammar for concision, list unresolved questions at end.

**Skills**: Activate `geo-llmstxt` (id `doddle.seo.geo-llmstxt`) — agent `geo-specialist`.

**Toolkit**: `dseo llmstxt <url|file> [--generate]` — fetch and validate structure, or crawl and draft one.

## Workflow

1. **Run** `dseo llmstxt <url> --json`. If `llms.txt.present` is false, offer `--generate` rather than reporting an error.
2. **Validate** from `llms.txt.errors[]` — missing H1 name, no link lines, broken sections.
3. **Draft** with `--generate` when asked, then edit the `generated` draft and state it is a draft.

## Output

Present / absent · structure errors · counts (sections, links) · the drafted file if generated. Note llms.txt adoption is unproven — it is a hint, never a ranking factor.

Expected arguments: url-or-file

Arguments supplied: $ARGUMENTS
