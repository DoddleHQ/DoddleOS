# Local search checklist

Reference for `seo-local`. The `dseo schema` envelope validates only the required properties
(`LocalBusiness` → `name`, `address`). Everything below is **advisory**: confirm each item by hand,
from a connected tool, or from a user-supplied export, and record a status. Never assert a check
you have not made.

These rules apply to **any** Google Business Profile — a shop, tradesperson, clinic, law firm or
online service. Adapt the evidence to the business, not the other way round.

## LocalBusiness markup

Author the node so the visible page and markup agree:

| Property | Checker status | Note |
|----------|----------------|------|
| `name` | required → error | Exactly the name used on GBP |
| `address` (`PostalAddress`) | required → error | `streetAddress` (incl. suite/unit), `addressLocality`, `addressRegion`, `postalCode`, `addressCountry` |
| `telephone` | recommended → warning | Match the canonical NAP phone exactly; not a campaign tracking number unless it is the canonical number |
| `url` | not checked | The location/service page URL |
| `geo` (`GeoCoordinates`) | recommended → warning | `latitude`, `longitude` |
| `openingHoursSpecification` | recommended → warning | Days, opens, closes; include holiday/special hours where applicable |
| `priceRange` | recommended → warning | A tier symbol — not a market claim |
| `sameAs` | recommended → warning | GBP, social, review and directory profiles |
| `areaServed` | recommended → warning | For service-area businesses |
| `@type` | — | Use the most specific subtype that actually fits; else `LocalBusiness` |

The six recommended properties are checked for **presence only** — an empty string or `null` counts
as present as far as the checker is concerned. Values, and whether markup matches the rendered page,
must be confirmed by hand and tagged `advisory`.

## Operating checklist

| # | Rule | “Done” looks like | How to verify |
|---|------|-------------------|---------------|
| 1 | **Baseline first** | SERP, grid/export, GBP, review, citation, mobile and attribution baseline recorded with source/date/window | `local-baseline-scorecard.md` |
| 2 | **Keyword/page map** | Services, case types, treatments and towns mapped to buying/comparison/question intent and a page owner | `local-keyword-map.md` |
| 3 | **Categories** | Primary category is the most specific accurate category; secondary categories only for real services; competitor categories checked without copying unsupported categories | Live GBP category list and map-pack competitors |
| 4 | **Practitioner profiles** | Eligible people have correctly named individual listings; one business location has one business listing | Compare booking identities and existing listings; merge duplicates |
| 5 | **Services, booking and areas** | Every genuine service has a description; real prices only where published; booking link works; service areas are real and realistic; after-hours availability is truthful | GBP services, hours, areas, booking link and website |
| 6 | **Service and town pages** | One useful page per major service and priority town; unique local proof, CTAs, internal links and matching schema; no city-name-only swaps | Open pages; compare for doorway duplication; `local-pages` |
| 7 | **Payment/coverage** | Accepted payments, financing and insurance/coverage are stated only when confirmed | Website and business confirmation |
| 8 | **Photos and consent** | Real exterior, access, reception, service area, signage and team photos; before/after/client images have required consent | GBP photo set, consent records or business confirmation |
| 9 | **Citations and NAP** | Canonical NAP locked; old name/phone/address searched; core and industry directories claimed/corrected; suite/unit included; no tracking-number drift | Citation log; `citation-sources.md` |
| 10 | **Reviews** | Neutral ask to every real customer; steady cadence; 90-day competitor velocity recorded; no incentives, gating, scripts, quotas or suppression; every review answered with privacy-safe language | Review export/sample, ask flow and response log |
| 11 | **Local authority** | Relevant Chamber, association, press, sponsorship, partner, alumni and community links earned; no link marketplace | Placement list and outreach record |
| 12 | **Posts and profile content** | Sustainable post cadence; current profile-content policy followed; no prohibited contact details/links; Q&A/AI-Ask fields kept complete | GBP posts, profile fields and current policy |
| 13 | **Trust/YMYL** | Author/reviewer/provider bios, sources, About, NAP, consent and regulated-claim review are present where relevant | `local-ymyl-content.md` |
| 14 | **AI visibility** | Fixed local prompt set recorded monthly; Ask Maps checked; AI crawlers accessible; GA4/GSC/Bing/intake sources reviewed | `local-ai-visibility.md`, `geo-monitor`, `geo-crawlers` |
| 15 | **Attribution** | GBP website URL tagged under the agreed UTM taxonomy; calls, forms, bookings and intake source recorded | Analytics, call log and CRM/intake form |
| 16 | **90-day loop** | Baseline → GBP/reviews/citations → website/pages → links/AI → re-audit, with one major change tested at a time | `local-90-day-plan.md` |

## Local rank and live GBP data

No configured tool provides local-pack/map-grid positions or live profile data. The Google
Business Profile integration is a **stub**: `getBusinessProfile`, `listReviews`, `getInsights` and
`createPost` are planned, not live.

- Report local-pack and map-grid positions as `⚠️ NOT AVAILABLE — no local-rank tool configured`
  unless the user supplies a dated grid/rank export.
- Treat manual SERP and AI-prompt observations as `advisory`.
- Before recommending or making any live profile edit, state that the change is manual and needs
  the owner's approval.
- Do not treat quoted search-result counts, case-study rankings or generic industry targets as
  measured client metrics.
