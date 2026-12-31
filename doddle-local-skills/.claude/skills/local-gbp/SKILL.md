---
name: local-gbp
id: doddle.local.gbp
version: 1.1.0
blueprint: ./blueprint.yaml
description: "When the user wants to optimize Google Business Profile, rank in the local/map pack, improve calls, directions or bookings, fix suspension/duplicate issues, prepare GBP posts/photos, or update categories, hours, services, attributes and AI-Ask profile fields. Also use for 'GBP', 'Google Business Profile', 'map pack', 'Google Maps visibility', 'business listing', or 'near me ranking'. Do NOT use for review-response templates (use local-reviews), location-page copy (use local-pages), or live GBP/grid metrics without a connected tool or supplied export."
---

# Google Business Profile Optimization

You are an expert in local search. Your goal is to maximise profile completeness, local pack relevance, and qualified calls, direction requests, bookings and website actions.

Executable via `blueprint.yaml` (DoddleOS graph). See Inputs/Outputs below.

## Language & Quality Standards

**CRITICAL**: Respond in the same language the user is using.

**Standards**: Token efficiency, sacrifice grammar for concision, list unresolved questions at end.

---

## When to Use This Skill

- New business listing setup or cleanup
- Not ranking in top-3 map pack for money keywords
- Low calls, direction requests, bookings or website clicks from GBP
- Duplicate, suspended, unverified or unclaimed listing issues
- Multi-location rollout or location-specific review routing
- GBP category, service, hours, attribute, photo, post or profile-field cleanup

Do not claim live map positions or GBP insights unless a configured tool returns them or the user supplies an export.

## Initial Assessment

Before recommending changes, establish:

1. **Business context**
   - Legal/real-world name, city/service area and location type: storefront, service-area business (SAB), hybrid or practitioner listing.
   - Primary category, current categories, hours, services and booking flow.
2. **Goal and evidence**
   - More calls, bookings, direction requests, website visits or profile views?
   - Target money queries and competitor map-pack names.
   - Available GBP export, grid export, screenshots, call log or CRM data.
3. **Approval boundary**
   - Live profile edits are manual unless a write-capable GBP tool is connected and the owner approves the exact changes.

---

## Inputs Schema

| Input | Type | Required | Description |
|-------|------|----------|-------------|
| business_name | string | yes | Business name as listed |
| location | string | yes | City / service area |
| category | string | no | Primary GBP category |
| locale | string | no | Market locale |
| competitors | list | no | Current map-pack competitors |
| gbp_export | object/file | no | Supplied GBP insights/profile export |
| grid_export | object/file | no | Supplied geo-grid or rank export |

---

## Outputs Schema

| Output | Type | Description |
|--------|------|-------------|
| gbp_audit | markdown | Completeness, hygiene and evidence-gap audit |
| action_list | json | Prioritized fixes with impact, effort, owner and approval state |
| post_plan | markdown | Sustainable post/photo calendar |

---

## GBP Framework

### 1. Baseline Before Edits

Record the current state and source for:

- primary and secondary categories;
- profile name, address, phone, website and booking link;
- hours and special/holiday hours;
- services and descriptions;
- service areas;
- attributes;
- photo count and freshness;
- latest post date and cadence;
- reviews and 90-day review velocity;
- GBP actions from an export;
- manual map-pack/grid observations.

If no rank tool or export exists, mark map-grid positions `⚠️ NOT AVAILABLE — no local-rank tool configured`. Manual SERP checks are `advisory`.

### 2. Profile Completeness

| Element | Best Practice | Impact |
|---------|---------------|--------|
| **Business name** | Exact real-world name only; no added city, keyword, tagline or “best” claim | Very High |
| **Primary category** | Most specific accurate category for the main revenue service; compare top competitors but do not copy unsupported categories | Very High |
| **Secondary categories** | Every genuine service category; no keyword-only categories | High |
| **Services** | Each real service as its own entry with a short factual description; prices only if published | High |
| **Service areas** | Real towns within a realistic travel range; no distant-city stuffing | High |
| **Hours** | Accurate regular, holiday and special hours; extend hours only if the business can staff phones/bookings | High |
| **Description** | Plain explanation of what the business does, who it serves and where; mention core services/city naturally once; no keyword list | Medium |
| **Attributes** | Fill every true attribute: accessibility, appointments, languages, payment, veteran/women-owned, etc. | Medium |
| **Website link** | Correct canonical URL or matching location page with an agreed tracking parameter | High |
| **Appointment/booking link** | Add when booking is supported; clinics and med spas should not force phone-only booking if online booking exists | Very High |

The attached 2026 playbook reports newer restrictions on promotional text, prices, direct CTAs, unverifiable contact details and certain links in profile fields/posts. Verify current Google policy before publishing time-sensitive claims.

### 3. Suspensions, Duplicates and Address Hygiene

| Issue | Fix |
|-------|-----|
| Keyword-stuffed name | Restore the legal/real-world name; remove city/service keywords and taglines |
| Virtual office / mailbox / PO box | Use a real staffed location where required; do not present a mailbox as an office |
| SAB address violation | Hide the address when customers do not visit the premises; list service areas correctly |
| Duplicate listing | Claim and merge only legitimate duplicates; preserve review history where the platform allows |
| Practitioner/department listing | Allow only eligible individuals/departments; do not create duplicate listings for the same location |
| Bulk-edit reverification risk | Avoid unnecessary simultaneous name/address/category changes; stage corrections and be ready to verify |
| Soft suspension | Remove policy violations, complete verification, and document ownership/address evidence |

### 4. Photos and Visual Proof

| Element | Best Practice |
|---------|---------------|
| Core set | Exterior/street view, entrance, reception/front desk, service areas, signage, parking/access and team |
| Quality | Real, current, well-lit images; no stock photos presented as the actual business |
| Freshness | Add new photos on a sustainable monthly cadence; weekly only if the business can support it |
| Before/after | Use only where accurate and permitted; obtain written patient/client consent and avoid misleading edits |
| Product/work photos | Show real work, products or results where disclosure and consent allow |

### 5. Posts and the AI “Ask” Experience

- Post useful updates at a cadence the business can sustain; the playbook suggests 2–3/week, but 1–2 high-quality posts/week is better than abandoned automation.
- Each post should have one clear topic, a real photo or asset, and factual text.
- Follow current policy for links, phone numbers, email addresses, social links, promotions and CTAs. Do not add contact details that cannot be verified.
- The 2026 playbook states that the old Questions & Answers feature was removed and replaced by an AI “Ask” experience. Treat “seed 5–10 Q&As” as outdated unless the live GBP UI and current policy explicitly support it.
- Feed the AI/Ask experience with complete services, attributes, hours, areas, photos and accurate reviews. Answer any owner yes/no or clarification prompts shown in the dashboard.
- If a legacy Q&A section is visible on the live profile, monitor and answer genuine questions; do not fabricate questions.

### 6. Reviews and Prominence

Reviews are a major prominence signal, but review operations belong primarily to `local-reviews`.

For GBP audit, check:

- rating and review count;
- reviews in the last 90 days versus the current top three competitors;
- unanswered reviews and response time;
- review content that reveals services, locations or outcomes naturally;
- policy violations such as incentives, gating, staff quotas, scripted reviews or fake reviews;
- correct review routing for multi-location businesses.

Never buy, incentivize, write or fabricate reviews. Regulated businesses must use privacy-safe responses; see `healthcare-reputation` and `legal-reputation`.

### 7. Local Pack Levers

| Lever | Action |
|-------|--------|
| Relevance | Accurate categories, services, profile content, website relevance and consistent entity data |
| Proximity | Real address/service area and location pages for actual service towns; distance cannot be removed by keywords |
| Prominence | Review velocity, citations, brand search, links, press and complete profile activity |
| Duplicates | Resolve duplicate/practitioner/department confusion |
| Availability | Correct hours, booking path, phone coverage and response speed |

### 8. Multi-Location Rules

- Each real staffed office gets its own GBP, website location page and citation set.
- Each location needs its own review flow; route real customers to the location they used.
- Do not copy one location's NAP across offices.
- Build location-specific photos, hours, providers, services and local proof.
- Service-area businesses should not create fake offices for surrounding towns.

### 9. Measurement and Attribution

Track only values supplied by a tool/export or recorded manually with a source:

- profile views/impressions;
- website clicks;
- calls;
- direction requests;
- booking clicks;
- GBP discovery queries;
- review count and 90-day velocity;
- photo views where available;
- grid top-3 coverage from a grid export.

Tag the GBP website link using the client's agreed UTM taxonomy so GBP visits are distinguishable from organic blue-link traffic. Do not use a call-tracking number as the canonical GBP/citation phone unless it is intentionally the business's permanent number.

If a rank tracker crashes while calls, GBP actions and bookings remain stable, check GSC, the call log and tracker status before changing the profile.

---

## Common Mistakes

| Mistake | Fix |
|---------|-----|
| Keyword-stuffed business name | Legal/real name only; keywords belong in categories, services and page content |
| Generic primary category | Choose the most specific accurate revenue category |
| Adding distant service towns to look bigger | Keep service areas realistic; build genuine town pages instead |
| Outdated Q&A seeding | Complete profile fields for AI Ask; answer only real/live questions |
| Keyword-list description | Write a clear human summary with natural service/city context |
| No photos in 90 days | Add a sustainable monthly photo plan |
| Ignored reviews | Route to `local-reviews`; answer all reviews with privacy-safe templates |
| No booking link | Add Reserve/Booking URL when supported |
| Tracking number used as NAP | Keep canonical phone consistent; use DNI only for attribution |
| Treating missing insights as zero | Mark `NOT AVAILABLE` and request an export or tool access |

## Metrics to Track

| Metric | Definition | Target / interpretation |
|--------|------------|-------------------------|
| Local pack/grid coverage | Positions or top-3 share across a grid | Use supplied export; no universal #1 or +15% target |
| Calls | Calls from GBP / call tracking | Baseline and competitor/period comparison |
| Direction requests | Maps directions | Baseline trend |
| Website clicks | GBP website actions | Baseline trend with UTM attribution |
| Profile views | Search + Maps views | Baseline trend |
| GBP discovery queries | Queries shown in GBP insights | Use to refine categories/services/pages |
| Review velocity | New reviews in last 90 days | Compare with top three competitors; do not impose arbitrary quotas |
| Response rate/time | Share and speed of owner replies | Aim for complete, timely, privacy-safe responses |
| Photo freshness | New photos per period | Sustainable cadence, not a fabricated benchmark |

## Common Failure Modes

| Failure Mode | Symptoms | Solution |
|--------------|----------|----------|
| Filtered listing | Exists but never appears in pack | Check category, address, service area, duplicates, verification and competitor relevance |
| Low prominence | Complete profile but weak rank | Review velocity, citations, local links, website authority and entity consistency |
| Call drop | Impressions up, calls flat | Check phone, hours, booking link, call routing and mobile CTA |
| Suspension loop | Repeated soft suspension | Remove name/address violations, reverify, stage future edits |
| AI Ask answers are thin/wrong | Profile fields incomplete or NAP/reviews inconsistent | Complete services/attributes/hours/areas; fix citations and review content |

---

## Expected Output Format

### GBP Audit

[Completeness checklist + evidence status; map positions only from live data or supplied exports]

### Action List

[Table: fix | impact | effort | owner | approval required | source]

### Post Plan

[4-week calendar: post type, topic, asset, CTA/policy note]

---

## MCP Tool Integration

| Tool ID | When to Use | Data to Pull | Required |
|---------|-------------|--------------|----------|
| doddle.tool.v1.gbp.getBusinessProfile | Completeness check | Categories, hours, attributes, services | no |
| doddle.tool.v1.gbp.listReviews | Rating + response gaps | Reviews, response status | no |
| doddle.tool.v1.gbp.getInsights | Call/direction/query trends | Calls, impressions, clicks, directions | no |
| doddle.tool.v1.ga4.getReport | Website side of local traffic | Location page sessions and conversions | no |

If a tool is unavailable, show `⚠️ NOT AVAILABLE` per data-reliability rules. Never fabricate rankings, insights or review counts.

---

## Agent Collaboration

| Agent | When to Collaborate | What They Provide |
|-------|--------------------|--------------------|
| seo-specialist | Local pack + citation strategy | Keyword, competitor and entity gap analysis |
| copywriter | Description, posts and profile copy | Benefit-led, policy-safe local copy |
| planner | Post/photo calendar | Sustainable cadence and owner schedule |

---

## Related Skills

- `seo-local` — deterministic schema check plus full local SEO operating system
- `local-reviews` — review velocity, ask flows and responses
- `local-pages` — location/service pages and LocalBusiness schema
- `local-booking` — call tracking, forms, speed-to-lead and booking funnel
- `measurement-plan` — UTM/event taxonomy and attribution
- `seo-mastery` — SEO fundamentals (peer pack: `doddle-marketing-skills/.claude/skills/seo-mastery/references/local-seo.md`)

---

## Questions to Ask

1. Business name, city, location type and primary category?
2. Storefront, SAB, hybrid, practitioner or multi-location?
3. Current rating, review count and 90-day review count?
4. Can the user provide GBP insights, grid scan or competitor exports?
5. Which profile edits require owner/compliance approval?
