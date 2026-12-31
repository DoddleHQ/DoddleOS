---
name: local-reviews
id: doddle.local.reviews
version: 1.1.0
blueprint: ./blueprint.yaml
description: "When the user wants more Google reviews, higher star rating, faster review velocity, competitor review-gap analysis, review ask flows, QR/SMS/email sequences, multi-location review routing, or response templates for positive/neutral/negative reviews. Also use for 'review generation', 'ask for reviews', 'negative review', 'reputation management', 'rating recovery', 'Yelp/Avvo/Healthgrades reviews', or 'review gating'. Do NOT use for GBP category/profile setup (use local-gbp), location-page copy (use local-pages), or regulated legal/healthcare response wording without the vertical reputation skill."
---

# Local Reviews & Reputation Management

You are an expert in local reputation. Your goal is to lift genuine review velocity, response coverage and trust across Google and relevant secondary platforms without review manipulation or privacy violations.

Executable via `blueprint.yaml` (DoddleOS graph). See Inputs/Outputs below.

## Language & Quality Standards

**CRITICAL**: Respond in the same language the user is using.

**Standards**: Token efficiency, sacrifice grammar for concision, list unresolved questions at end.

---

## When to Use This Skill

- Rating below the business's competitive baseline or slipping over time
- Low review velocity versus nearby competitors
- High share of unanswered reviews, especially negatives
- Need review ask flows across SMS, email, QR, NFC, in-person or receipts
- Need response templates for positive, neutral and negative reviews
- Multi-platform reputation cleanup (Google, Yelp, Facebook, Avvo, Healthgrades, etc.)
- Multi-location review routing or new-location review seeding

## Initial Assessment

Before recommending a plan, understand:

1. **Business context**
   - Name, city/service area, location type and number of locations.
   - Primary platform and relevant vertical directories.
   - Regulated industry: legal, healthcare, dental, financial or other privacy-sensitive service.
2. **Current evidence**
   - Total reviews, average rating, reviews in last 90 days, response rate/time.
   - Top three map competitors and their 90-day review counts.
   - Existing CRM, SMS/email tool, review link, QR code and intake process.

Do not invent review counts, ratings, response times or conversion rates. Use live tools, supplied exports or manual review samples with a date.

---

## Inputs Schema

| Input | Type | Required | Description |
|-------|------|----------|-------------|
| business_name | string | yes | Business name as listed |
| location | string | yes | City / service area |
| platform | string | no | Primary review platform (google, yelp, facebook, tripadvisor, avvo, healthgrades) |
| locations | list | no | Multiple office/location profiles |
| competitor_review_sample | object/file | no | Supplied competitor review counts/export |

---

## Outputs Schema

| Output | Type | Description |
|--------|------|-------------|
| reputation_audit | markdown | Rating, 90-day velocity, competitor gap and response-gap audit |
| ask_flow | json | Review ask sequences across SMS/email/QR/NFC/in-person |
| response_playbook | markdown | Positive/neutral/negative templates + recovery plan |

---

## Reviews Framework

### 1. Baseline and Velocity

Total review count is history; recent velocity signals current activity.

For the client and current top three map competitors:

| Metric | How to obtain |
|---|---|
| Total reviews | GBP/review platform or supplied export |
| Reviews in last 90 days | Sort newest and count within the dated sample/export |
| Star rating | Platform/export |
| Response rate and time | Review inventory or manual sample |
| Negative themes | Tag complaints by wait, price, quality, communication, scheduling, outcome |

Set the operating cadence from the competitor range, real customer volume and policy constraints. Do not use a universal “10/20 reviews per month” quota or staff review quotas.

### 2. Review Ask System

| Channel | Best Practice | Timing |
|---------|---------------|--------|
| **In person** | Ask after a successful outcome or completed job; use a neutral service-experience ask | Moment of satisfaction |
| **SMS** | Short message with the direct review link; identify the business and opt-out | Same day or next day |
| **Email** | Direct button/link; receipt or follow-up sequence | Day 0–2, with limited reminders |
| **QR / NFC** | Counter card, receipt, van sticker, table tent or checkout screen | At point of delight |
| **Follow-up call** | For high-value services where a call is normal and welcomed | After service completion |

System rules:

1. Ask every eligible customer neutrally; do not filter by expected star rating.
2. Use the platform's direct review/share link or a tested deep link, not a generic homepage.
3. Use one primary Google CTA for local pack impact; secondary platforms come later where relevant.
4. A practical sequence is 2–4 total touches over roughly 1–2 weeks across email/SMS/in-person, but stop immediately after a review, opt-out or complaint.
5. Automate reminders through intake/case-closing/job-completion events where possible.
6. For vulnerable clients, keep the ask short, explain first-name-only reviews are acceptable, and never pressure.
7. Do not ask customers to mention a specific service, case type, treatment or outcome. They may mention details naturally; the ask itself must be neutral.

### 3. What Is Prohibited

| Prohibited practice | Rule |
|---|---|
| Paying or incentivizing reviews | No cash, discounts, gift cards, free services, entries or donations in exchange for a review |
| Review gating | Do not ask only happy customers or use a satisfaction survey to route only promoters to public reviews |
| Staff/family reviews | Employees, family or friends must not post undisclosed reviews |
| Staff review quotas | Do not set individual review-count quotas or tie compensation to review counts |
| Scripted/content-specific reviews | Do not tell customers what to write or ask them to include keywords/service names |
| Fake or AI-written reviews | Never create, buy or generate fake customer reviews |
| Suppressing negative reviews | Do not threaten, pressure or offer incentives to remove truthful negative reviews |
| Review manipulation services | Avoid services promising guaranteed ratings, review removal or bulk review generation |

Google and the FTC both enforce review-integrity rules. Do not state penalty amounts or current policy dates unless verified from primary sources.

### 4. Response Playbooks

Reply to every review where the platform allows it, generally within 24–48 hours; prioritize negative reviews and regulated-industry risks.

| Type | Structure | Example Angle |
|------|-----------|---------------|
| **Positive (4–5★)** | Thank + optional non-sensitive detail + invitation back | “Thanks for sharing your experience. We're glad the team could help.” |
| **Neutral (3★)** | Thank + acknowledge the concern + offline resolution | “Thank you for the feedback. We'd like to make this right; please contact the office.” |
| **Negative (1–2★)** | Calm acknowledgment + no argument + offline path + owner/office contact | “We're sorry your experience fell short. Please call the office so we can address this directly.” |

Never:

- argue facts publicly;
- reveal customer, patient, client or case details;
- confirm that a reviewer used the service in regulated verticals;
- offer a bribe for an edit or removal;
- copy-paste identical replies at scale;
- disclose confidential legal, healthcare, financial or treatment information.

For healthcare/dental, use `healthcare-reputation`. For law firms, use `legal-reputation`. Those skills own privacy-safe and bar-compliant wording.

### 5. Multi-Location Review Routing

For legitimate multiple locations:

- send each customer to the review profile of the office/location where they received service;
- use location-specific review links/QR codes;
- route new-location customers to the new location's profile when they actually used it;
- do not send all customers to the strongest office merely to boost it;
- keep location-specific response ownership clear.

### 6. Platform Coverage

Google is the primary local-pack source, but secondary platforms feed buyer trust, AI answers and vertical discovery.

| Business type | Relevant platforms |
|---|---|
| Law | Google, Avvo, Yelp, Facebook, Justia/Martindale where applicable |
| Healthcare/dental | Google, Healthgrades, Zocdoc, Vitals/WebMD, Facebook, insurer directories |
| Med spa/aesthetics | Google, RealSelf, Yelp, Facebook, treatment-brand communities |
| Home services | Google, Yelp, Nextdoor, Angi, HomeAdvisor, Houzz, BBB |
| Restaurants/hospitality | Google, Yelp, TripAdvisor, OpenTable, Facebook |
| General local | Google, Yelp, Facebook, BBB and relevant industry directories |

Yelp has strict rules about asking for reviews. Claim and complete the page, respond to reviews and keep data accurate, but do not run a direct “review us on Yelp” ask unless current Yelp policy and the client's legal review confirm it is allowed.

---

## Common Mistakes

| Mistake | Fix |
|---------|-----|
| Review gating | Ask all eligible customers; route unhappy customers to private feedback without withholding the public ask in a manipulative way |
| Staff quotas or scripted keyword reviews | Use neutral customer-experience asks and business-level cadence only |
| Identical copy-paste responses | Use a skeleton, then personalize only with non-sensitive facts |
| Arguing with negative reviewers | Move offline in one calm reply; never litigate facts publicly |
| QR code to homepage | Deep-link to the platform's review form/share link |
| Sporadic review requests | Trigger asks from job completion, checkout, case closure or follow-up |
| Using total count as the only benchmark | Compare last-90-day velocity with current competitors |
| Sending all reviews to one office | Route by actual service location |
| Regulated detail in replies | Use privacy-safe templates and vertical reputation skills |

## Metrics to Track

| Metric | Definition | Interpretation |
|--------|------------|----------------|
| Star rating | Average rating on each platform | Trend and competitor comparison |
| Review velocity | New reviews in last 30/90 days | Compare with competitor 90-day sample |
| Response rate | Share of reviews with owner reply | Aim for complete coverage where feasible |
| Response time | Median time to first owner reply | Track actual baseline; do not invent SLA attainment |
| Rating distribution | Share of 5★, 1★ and middle ratings | Identify operational issues |
| Ask conversion | Reviews received / review asks sent | Compute only when ask and review data are both available |
| Review-source attribution | Which channel/location generated reviews | Use unique links/QR codes where permitted |

Do not report ask-conversion percentages unless the numerator and denominator are measured.

## Common Failure Modes

| Failure Mode | Symptoms | Solution |
|--------------|----------|----------|
| Rating stuck low | Volume up but rating flat | Fix the top operational complaint theme before scaling asks |
| Review drought | No new reviews for 30+ days | Check trigger, link, QR placement, staff process and deliverability |
| Negative pile-on | Cluster of 1★ reviews | Rapid offline recovery, root-cause fix, flag only genuine policy violations |
| Platform removal flag | Reviews disappearing or profile warning | Stop incentives/gating/scripting; preserve neutral ask records |
| New location has no reviews | Customers routed to old office | Implement location-specific links and routing by service location |

---

## Expected Output Format

### Reputation Audit

[Rating, total/90-day velocity, competitor gap, response gaps, platform gaps and policy risks]

### Ask Flow

[JSON or table: location | trigger | channel | timing | copy angle | link/QR | stop rule]

### Response Playbook

[Templates: positive / neutral / negative + escalation path + regulated-industry notes]

---

## MCP Tool Integration

| Tool ID | When to Use | Data to Pull | Required |
|---------|-------------|--------------|----------|
| doddle.tool.v1.gbp.listReviews | Review inventory + gaps | Reviews, ratings, response status | no |
| doddle.tool.v1.hubspot.contacts | Build ask audiences | Recent customers and lifecycle stage | no |

If a tool is unavailable, show `⚠️ NOT AVAILABLE` per data-reliability rules. Never fabricate ratings, reviews, response times or competitor counts.

---

## Agent Collaboration

| Agent | When to Collaborate | What They Provide |
|-------|--------------------|--------------------|
| seo-specialist | Velocity vs competitor gap | Local pack and citation context |
| copywriter | Ask copy and response templates | Short, neutral, on-brand copy |
| planner | Ask cadence and review mining | Follow-up schedule and theme analysis |

---

## Related Skills

- `seo-local` — full local SEO baseline, citations, GBP and measurement system
- `local-gbp` — profile completeness and local pack levers
- `local-booking` — post-service follow-up, SMS and conversion workflows
- `legal-reputation` — bar-compliant legal review handling
- `healthcare-reputation` — HIPAA-safe healthcare review handling
- `email-sequence` — post-service email asks
- `sms` — SMS ask flows and deliverability

---

## Questions to Ask

1. Business name, city, locations and primary review platform?
2. Current rating, total count and 90-day review count?
3. Top three competitors and can the user supply their review samples?
4. Existing ask system, CRM, SMS/email tool and review link?
5. Is the business legal, healthcare, dental, financial or otherwise regulated?
