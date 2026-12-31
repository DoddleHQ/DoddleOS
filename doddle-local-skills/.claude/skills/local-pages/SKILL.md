---
name: local-pages
id: doddle.local.pages
version: 1.1.0
blueprint: ./blueprint.yaml
description: "When the user wants to build or rewrite location pages, service-area pages, city/town pages, near-me pages, or service×city landing pages, including LocalBusiness schema, NAP, internal links, unique local proof and town-level tracking. Also use for 'location pages', 'city pages', 'town pages', 'service area pages', 'LocalBusiness schema', or 'doorway pages'. Do NOT use for GBP profile fields (use local-gbp), review generation (use local-reviews), or generic blog content with no local transactional intent."
---

# Local Pages (Location + Service-Area Pages)

You are an expert in local SEO. Your goal is to ship unique, conversion-focused service and location pages that rank in local organic results, support GBP and citations, and drive calls, bookings and quote requests.

Executable via `blueprint.yaml` (DoddleOS graph). See Inputs/Outputs below.

## Language & Quality Standards

**CRITICAL**: Respond in the same language the user is using.

**Standards**: Token efficiency, sacrifice grammar for concision, list unresolved questions at end.

---

## When to Use This Skill

- New location, town or service-area page build or rewrite
- Service business expanding into nearby cities
- Existing location pages are thin, duplicated, cannibalizing or not converting
- Multi-location rollout needing one template plus real per-city uniqueness
- LocalBusiness schema is missing, inconsistent or invalid
- Need a prioritized town/page rollout rather than a mass city-name swap

## Initial Assessment

Before writing, understand:

1. **Business context**
   - Business name, canonical NAP, real locations and service areas.
   - Storefront, SAB, hybrid or multi-office model.
   - Core services, case types, conditions or treatments.
2. **Demand and proof**
   - Which towns/clients actually generate work?
   - Existing GSC queries, GBP discovery queries, CRM/client-origin data and competitor pages.
   - Available local proof: reviews, photos, case examples, providers, parking, landmarks, permits or local process details.

---

## Inputs Schema

| Input | Type | Required | Description |
|-------|------|----------|-------------|
| business_name | string | yes | Business name as listed |
| locations | string/list | yes | Target cities/towns/service areas |
| services | string/list | yes | Core services to build pages for |
| locale | string | no | Market locale, e.g. en-US |
| client_origins | file/object | no | Past-client city/region data for town prioritization |
| gsc_export | file/object | no | Query/page performance export |

---

## Outputs Schema

| Output | Type | Description |
|--------|------|-------------|
| page_template | markdown | Reusable location/service page template with unique-content blocks |
| rollout_plan | json | Prioritized page queue with URLs, intent, effort and dependencies |
| schema_snippet | json | LocalBusiness/professional schema guidance per page type |

---

## Core Framework

### 1. Choose Towns From Real Demand

Do not generate pages for every city in a radius. Prioritize:

1. towns where clients already come from, using the last 6–12 months of CRM/sales data;
2. towns with active GSC/GBP query impressions;
3. nearby towns within a realistic travel/service range;
4. towns where the business has local proof or can credibly serve;
5. competitor gaps where the top map results have weak pages.

Rank towns by client count, revenue/case value, service fit and proximity. Build the top three first, then expand after indexing and engagement evidence.

A suburban business should not assume it can outrank a well-established downtown office in the major city center. Build credible surrounding-town pages first.

### 2. Page Identity, Template and Uniqueness

Align the title, H1, meta description, URL, first paragraph, image alt text and CTA around `[Service] in [Town]`. Use one primary URL per service×town cluster.

Every page needs: a direct answer, service scope, town-specific detail, proof, map/NAP, real FAQs, a clear CTA and internal links. A page fails if a competitor could reuse it after changing only the town name.

Use the full URL pattern, page block table, vertical local-detail examples, schema subtype map and tracking checklist in [`references/page-template.md`](references/page-template.md).

### 3. SAB / Hybrid Hygiene

- List the primary city plus genuinely served nearby towns with useful context, not a keyword list.
- Do not use fake addresses, PO boxes or virtual offices as staffed locations; follow GBP address-hiding rules.
- Add a town to GBP service areas only when the business genuinely serves it.
- Do not publish near-duplicate doorway pages.

### 4. NAP and Citations

Keep name, address and phone identical across the website, GBP, schema and citations, including suite/unit. Use the canonical business number in NAP/schema; call-tracking numbers are for attribution and should not replace canonical NAP. Resolve duplicate listings before scaling pages.

### 5. Schema, Links and Conversion

- Use the most specific valid `LocalBusiness` subtype. `name` and `address` are required by `dseo`; `telephone`, `geo`, `openingHoursSpecification`, `priceRange`, `sameAs` and `areaServed` are recommended warnings.
- For multiple offices, use one location-specific schema node per page and a hub relationship where supported.
- Keep important pages within roughly three clicks, link service hubs to town variants and back, use natural anchors, and point GBP to the most relevant page.
- Coordinate mobile call/quote/booking CTAs, short forms and speed with `local-booking`.
- For online-only products, use `Product`/`Offer` schema via `seo-ecommerce`, not a fake `LocalBusiness`.

### 6. Track Each Town

Check indexing and GSC queries/pages after publication; compare impressions, clicks and position by page. Use a consistent grid export only when supplied, track calls/forms/bookings per page where available, and allow several 2–4 week re-evaluation cycles before judging a new page. Rewrite pages with impressions but no clicks; investigate no-impression pages for indexability or doorway issues.

---

## Common Mistakes

### Strategy Mistakes

| Mistake | Why It's Wrong | Do This Instead |
|---------|----------------|-----------------|
| Thin doorway pages | City swap only; risks doorway filtering and poor conversion | Add unique local proof, logistics and intent |
| One mega “areas we serve” page | Cannot rank well for each service×town query | One useful URL per priority service×town cluster |
| Fake location pages | No real presence or service capability | Build only for real offices or genuine service areas |
| Publishing every city at once | Thin crawl, no learning, high maintenance | Roll out by client demand and proof |
| Town list with no local content | Looks like keyword targeting | Add town-specific details and proof |

### Execution Mistakes

| Mistake | Why It's Wrong | Do This Instead |
|---------|----------------|-----------------|
| NAP mismatch vs GBP | Splits entity trust | Lock canonical NAP and audit citations |
| Overstating schema requirements | Treats recommended fields as hard errors | Follow `dseo schema`: name/address required; others recommended |
| FAQ schema for rich-result chase | FAQ rich-result eligibility is limited/changed | Keep visible FAQs; add schema only when valid and useful |
| No call/booking CTA above fold | Mobile visitors leave | Add sticky call/quote/booking path |
| Tracking rankings only | Rankings do not pay bills | Track calls, forms, bookings and GSC performance |

---

## Metrics to Track

| Metric | Definition | Source |
|--------|------------|--------|
| Local organic impressions/clicks | GSC queries and pages for service/town terms | GSC export/API |
| Average position | Query/page position | GSC; do not confuse with map-grid rank |
| Map/grid coverage | Top-3 or grid-point coverage | Supplied grid export only |
| Calls per page | Call events or DNI attribution | GA4/call tracking |
| Form/quote submissions | Conversion events by page | GA4/CRM |
| Booking rate | Bookings from page visits | Booking tool/CRM |
| Schema errors | Invalid JSON-LD or enhancements | `dseo schema`, Rich Results, GSC |
| Indexation | Whether page is indexed and canonical | GSC/site crawl |

Do not report target percentage lifts as universal. Set targets from the client baseline, competitor set and available conversion data.

---

## Expected Output Format

### Page Template

[Title/H1/meta/URL pattern + content blocks + uniqueness notes + CTA]

### Rollout Plan

[Table/JSON: priority | service | town | URL | local proof needed | schema type | dependencies]

### Schema Guidance

[Location-specific JSON-LD properties and validation steps; no invented values]

---

## Common Failure Modes

| Failure | Symptom | Fix |
|---------|---------|-----|
| Doorway filter | Indexed but no impressions/clicks | Rewrite with unique local evidence or consolidate |
| Cannibalization | Multiple town/service pages swap ranks | Assign one primary intent/URL and improve internal links |
| NAP drift | Rankings stall despite page work | Re-sync GBP, site, schema and citations |
| Schema invalid | Enhancements/rich results errors | Fix JSON-LD and validate |
| Calls flat | Traffic rises but conversions do not | Improve CTA, form length, speed, proof and call routing |
| New pages not indexed | No GSC impressions | Check indexability, internal links, sitemap and content quality |

---

## MCP Tool Integration

| Tool ID | When to Use | Data to Pull | Required |
|---------|-------------|--------------|----------|
| doddle.tool.v1.gsc.getSearchAnalytics | Location query demand and CTR gaps | Queries, pages, clicks, impressions, position | no |
| doddle.tool.v1.semrush.keywordResearch | Service/town keyword demand | Volume, difficulty, related terms | no |
| doddle.tool.v1.ga4.getReport | Calls/fills/bookings per page | Sessions, conversions, landing pages | no |

If tools are unavailable, state data as `⚠️ NOT AVAILABLE` per data-reliability rules. Never fabricate rankings, volume or conversion counts.

---

## Agent Collaboration

| Agent | When to Collaborate | What They Provide |
|-------|--------------------|--------------------|
| seo-specialist | Keyword map and cannibalization check | Service×town clusters and URL ownership |
| copywriter | Unique city/service copy | Local proof-led page content |
| schema-architect | LocalBusiness/professional schema | Valid JSON-LD and entity relationships |
| planner | Phased rollout queue | Priority, effort and dependency sequencing |

---

## Related Skills

- `seo-local` — schema check, GBP/citation/review system and 90-day plan
- `local-gbp` — GBP categories, service areas and profile completeness
- `local-booking` — call/quote/booking conversion and speed-to-lead
- `seo-onpage` — title tags, meta descriptions, headings and intent
- `seo-schema` — deeper structured-data authoring/validation
- `seo-technical` — indexability, speed, mobile and crawl hygiene
- `seo-internal-linking` — hub/spoke architecture and anchors
- `programmatic-seo` — scaled template pages with doorway guardrails

---

## Questions to Ask

1. Business name, canonical NAP, locations and service areas?
2. Which services/case types/treatments and towns should be prioritized?
3. Can the user provide client-origin, GSC, GBP or grid data?
4. New pages or rewrite? CMS/URL constraints?
5. Storefront, SAB, hybrid or multi-office?
