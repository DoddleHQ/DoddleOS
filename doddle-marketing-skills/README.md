# Doddle Marketing OS

> Independent marketing OS pack: 70 skills covering the campaign pipeline, CRO, copy, SEO, growth, content, analytics, social platform execution, and more.

## Overview

Independent OS pack for [DoddleOS](https://github.com/DoddleHQ/DoddleOS). Installs and runs standalone. One of 20 peer packs (marketing + devops + WordPress + 17 other OS packs). Cross-pack binding only via blueprint `call` nodes where noted.

## Skills Included

| Group | Skills |
|-------|--------|
| Core | `marketing-fundamentals`, `marketing-psychology`, `marketing-ideas`, `seo-mastery`, `email-marketing`, `paid-advertising`, `content-strategy`, `analytics-attribution`, `brand-building`, `problem-solving` |
| CRO | `page-cro`, `form-cro`, `popup-cro`, `signup-flow-cro`, `onboarding-cro`, `paywall-upgrade-cro`, `ab-test-setup` |
| Content & Copy | `copywriting`, `copy-editing`, `email-sequence`, `conversion-copywriting` |
| SEO & Growth | `programmatic-seo`, `schema-markup`, `competitor-alternatives`, `launch-strategy`, `pricing-strategy`, `referral-program`, `free-tool-strategy`, `digital-pr`, `gsc-reporting`, `internal-linking` |
| Campaign Pipeline | `marketing-intake`, `campaign-plan`, `measurement-plan`, `budget-allocator`, `media-reallocator`, `creative-direction`, `ugc-creator`, `page-build-spec`, `claims-review`, `revops` |
| Social | `social-linkedin`, `social-instagram`, `social-tiktok`, `social-twitter`, `social-facebook`, `social-youtube`, `social-analytics`, `social-engagement`, `social-crisis`, `social-listening` |
| Specialized | `ai-seo`, `aso`, `churn-prevention`, `cold-email`, `community-building`, `customer-research`, `directory-submissions`, `events`, `image`, `influencer-marketing`, `lead-magnets`, `marketing-loops`, `offers`, `partnerships`, `product-led-growth`, `product-marketing`, `public-relations`, `sms`, `video-marketing`, `document-skills` (docx/pdf/pptx/xlsx) |

## SEO layer split

This pack keeps the **strategy** layer for search (`seo-mastery`, `schema-markup`,
`internal-linking`, `programmatic-seo`, `competitor-alternatives`, `ai-seo`).

The **deterministic audit** layer lives in the peer pack `doddle-seo-geo-skills`
(`doddle.seo.*`, 32 skills + the `dseo` toolkit): site crawl, computed technical/schema
scores, AI-crawler and `llms.txt` checks, AI visibility, cannibalisation and reporting.
When a request needs a *measured* SEO number, use `doddle.seo.*`; when it needs positioning
or content strategy, use this pack.

## Installation

```bash
/plugin marketplace add DoddleHQ/DoddleOS
```

> Per-pack plugin install is planned; install single packs via manual copy below.

Manual: `cp -r doddle-marketing-skills/.claude/skills/* your-project/.claude/skills/`
Agents (bundled, isolated): `cp -r doddle-marketing-skills/.claude/agents/* your-project/.claude/agents/`

## Agents (bundled)

Self-contained copies. No cross-pack agent refs: `brainstormer`, `brand-voice-guardian`, `continuity-specialist`, `conversion-optimizer`, `copywriter`, `email-wizard`, `planner`, `project-manager`, `researcher`, `sales-enabler`, `seo-specialist`.

## Optional bindings

Peer packs bind via blueprint `call` nodes (`type: call`, `ref: doddle.<domain>.<skill>`). No install dependency on any other pack. Kernel only: `doddle-core` spec v2 + `doddle.tool.v1` tools.

## Validate

```bash
python3 doddle-core/scripts/validate.py   # 0 errors target
```

## License

MIT License - Same as DoddleOS core
