---
description: Audit the backlink profile — referring domains, anchors, and what to prospect
---

## Language & Quality Standards

**CRITICAL**: Respond in the same language the user is using. If Vietnamese, respond in Vietnamese. If Spanish, respond in Spanish.

**Standards**: Token efficiency, sacrifice grammar for concision, list unresolved questions at end.

**Skills**: Activate `seo-backlinks` (id `doddle.seo.seo-backlinks`) — agent `seo-strategist`.

**Toolkit**: live `ahrefs.backlinks` (Ahrefs MCP) for the profile; `dseo audit` for the site baseline.

## Workflow

1. **Pull** the live profile with `doddle.tool.v1.ahrefs.backlinks`; if Ahrefs is not configured, print ⚠️ NOT AVAILABLE and continue with the site baseline.
2. **Baseline** the site with `dseo audit <domain>` so profile quality is read against the site it points to.
3. **Recommend** the prospecting angles that match what the profile is missing.

## Output

Profile health · anchor and referring-domain diversity · gap-based prospecting plan · what was not measured.

Expected arguments: domain

Arguments supplied: $ARGUMENTS
