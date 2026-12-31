# Doddle Local OS

> Local-services marketing skills for Google Business Profile, reviews, location pages, booking/call flows, and local ads.

## Overview

Independent OS pack for [DoddleOS](https://github.com/DoddleHQ/DoddleOS). Installs and runs standalone; binds to peer packs only via blueprint `call` nodes where noted. 5 specialised local skills covering discovery → call/booking → review.

## Skills Included

| Skill | Purpose | Command |
|-------|---------|---------|
| `local-gbp` | GBP completeness, AI-Ask fields, actions and multi-location hygiene | `/local:gbp` |
| `local-reviews` | Compliant review velocity, responses and multi-location routing | `/local:reviews` |
| `local-pages` | Evidence-based town/service pages, schema and town tracking | `/local:pages` |
| `local-booking` | Click-to-call, quote/booking flow, no-show recovery | `/local:booking` |
| `local-ads` | Local Services Ads + geo paid, call tracking | `/local:ads` |

## Installation

```bash
/plugin marketplace add DoddleHQ/DoddleOS
```

> Per-pack plugin install is planned; install single packs via manual copy below.

Manual: `cp -r doddle-local-skills/.claude/skills/* your-project/.claude/skills/`

## What Each Skill Covers

### local-gbp (Profile + Local Pack)
- Profile completeness (categories, hours, services, attributes)
- Photos, posts, products/services and AI-Ask profile fields
- Local pack relevance (proximity, relevance, prominence)
- GBP actions and supplied insights (calls, direction requests, impressions, queries)
- Suspension, duplicate, SAB and multi-location hygiene

### local-reviews (Reputation)
- Neutral review ask flows (SMS, email, QR, NFC, in-person)
- 90-day competitor velocity and response playbooks
- Policy guardrails against gating, incentives, quotas and scripted reviews
- Multi-location review routing
- Platform coverage (Google, Yelp, Facebook, Avvo, Healthgrades and industry)

### local-pages (Location SEO)
- Town/service-page selection from real client geography
- Unique location + service-area page templates with doorway-page guardrails
- NAP consistency, citations and LocalBusiness schema
- Internal linking hub (service ↔ town ↔ booking)
- Town-level GSC, grid-export and conversion tracking

### local-booking (Call → Booked Job)
- Click-to-call UX, call tracking numbers
- Quote/booking form (minimum fields, photo upload)
- Speed-to-lead (5-min response, missed-call textback)
- No-show + estimate-followup recovery

### local-ads (Paid Local)
- Local Services Ads (background check, responsiveness score)
- Geo-targeted search + call-only ads
- Call tracking + cost-per-booked-job attribution
- Budget split: LSA vs search vs retargeting

## Audit Coverage

| Audit Requirement | Skill |
|-------------------|-------|
| GBP completeness + local pack relevance | `local-gbp` |
| Rating + 90-day review velocity | `local-reviews` |
| Location page coverage + uniqueness | `local-pages` |
| Call/booking conversion | `local-booking` |
| Paid local efficiency | `local-ads` |
| Full local baseline, citations, AI visibility and 90-day plan | `seo-local` in `doddle-seo-geo-skills` |

## Optional bindings (peer packs, no install dependency)

Core [Doddle Marketing OS](https://github.com/DoddleHQ/DoddleOS) skills:
- `seo-mastery` - SEO fundamentals (+ `references/local-seo.md`)
- `programmatic-seo` - Location pages at scale
- `schema-markup` - LocalBusiness structured data
- `form-cro` - Quote/booking form optimisation
- `paid-advertising` - Paid fundamentals
- `analytics-attribution` - Call + booking attribution
- `email-sequence`, `sms` - Review asks + followup

## License

MIT License - Same as DoddleOS core
