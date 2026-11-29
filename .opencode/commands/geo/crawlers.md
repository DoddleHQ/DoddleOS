---
description: Audit AI-crawler access — search vs training vs user agents
---

## Language & Quality Standards

**CRITICAL**: Respond in the same language the user is using. If Vietnamese, respond in Vietnamese. If Spanish, respond in Spanish.

**Standards**: Token efficiency, sacrifice grammar for concision, list unresolved questions at end.

**Skills**: Activate `geo-crawlers` (id `doddle.seo.geo-crawlers`) — agent `geo-specialist`.

**Toolkit**: `dseo robots <url>` — per-crawler allow/block, search vs training classification, sitemaps.

## Workflow

1. **Run** `dseo robots <url> --json` and read the per-crawler decisions.
2. **Report** which AI crawlers are allowed, blocked, or trained on, and where the rules came from.
3. **Recommend** the minimal change to unblock discovery without opening training access.

## Output

Crawler decision table (agent → allowed/blocked → search/training) · sitemap references · the recommended rule change.

Expected arguments: url

Arguments supplied: $ARGUMENTS
