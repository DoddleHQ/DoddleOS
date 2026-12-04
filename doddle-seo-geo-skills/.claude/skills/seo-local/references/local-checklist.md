# Local search checklist

Reference for `seo-local`. The `dseo schema` envelope validates only the required properties
(`LocalBusiness` → `name`, `address`). Everything below is **advisory**: confirm each item by hand
and record a status. Never assert a check you have not made.

These rules apply to **any** Google Business Profile — a shop, a tradesperson, a clinic, a law
firm. Adapt the evidence to the business, not the other way round.

## LocalBusiness markup

Author the node so the visible page and the markup agree:

| Property | Checker status | Note |
|----------|----------------|------|
| `name` | required → error | Exactly the name used on GBP |
| `address` (`PostalAddress`) | required → error | `streetAddress` (incl. suite/unit), `addressLocality`, `addressRegion`, `postalCode`, `addressCountry` |
| `telephone` | recommended → warning | Match the NAP phone exactly |
| `url` | not checked | The location/service page URL |
| `geo` (`GeoCoordinates`) | recommended → warning | `latitude`, `longitude` |
| `openingHoursSpecification` | recommended → warning | Days, opens, closes |
| `priceRange` | recommended → warning | A tier symbol — not a market claim |
| `sameAs` | recommended → warning | GBP, social, directory profiles |
| `areaServed` | recommended → warning | For service-area businesses |
| `@type` | — | Use the most specific subtype that actually fits; else `LocalBusiness` |

The six recommended properties are checked for **presence only** — an empty string or `null` counts
as present as far as the checker is concerned. Values, and whether markup matches the rendered
page, must be confirmed by hand and tagged `advisory`. Subtypes (`Dentist`, `Restaurant`,
`ProfessionalService`, …) inherit both the required and the recommended checks without the
inferred base type being reported as markup.

## GBP operating standard (every business)

| # | Rule | "Done" looks like | How to verify | Class |
|---|------|-------------------|---------------|-------|
| 1 | **Categories** | Primary category = the core offering; secondary categories only for services genuinely provided; no keyword stuffing | Read the live profile's category list | advisory |
| 2 | **Individual practitioner profiles** | A person publicly booked under their own name has their own listing named with that name only; one business location has exactly one listing | Compare public booking identities and existing listings; merge duplicates, keep legitimate individuals | advisory |
| 3 | **Services and booking** | Every genuinely offered service listed; "from" prices only where the business publishes them; booking/appointment link enabled when supported; urgent or after-hours availability stated in hours and description | Read the services tab, hours, description and the live booking link | advisory |
| 4 | **Service pages** | One page per major service: unique content, price ranges where published, payment/financing options, proof (before/after, portfolio, case studies), named person who performs it; internal links from a hub | Open each page; compare for doorway duplication | advisory (`dseo schema` for markup only) |
| 5 | **Payment and coverage page** | Dedicated page listing every accepted payment method, financing option and third-party coverage scheme, with what each covers | Read the page; compare against the business's own payment terms | advisory |
| 6 | **Photos** | Real photos of the actual premises — exterior/street view, parking/access, reception/entry, working or service areas, team | View the GBP photo set; check against a site visit or the business's own confirmation | advisory |
| 7 | **Citations and NAP** | Bing Places, Apple Business Connect and all relevant industry/association/provider directories claimed and optimised; name, address and phone — **including suite/unit** — byte-identical everywhere | Check each listing; mark `consistent` / `mismatch` / `not checked`; include site footer and contact page | advisory |
| 8 | **Reviews** | Repeatable ask at the point of service; a few new genuine reviews each week; every review answered in generic, privacy-safe language — never confirming the person is a customer, what they bought or any personal detail; none bought, incentivised or written | Review sample and response log | advisory |
| 9 | **Local links and mentions** | Community sponsorship, local events and useful stories pitched to local press; mentions earned, not swapped | List the placements and how each was earned | advisory |
| 10 | **Posts** | Regular useful updates — offers, events, news, Q&A — at a sustainable cadence | Read the posts tab and dates | advisory (`createPost` is a planned tool) |
| 11 | **Metrics** | Calls, booking clicks and direction requests tracked; geo-grid rank by area; periodic check of AI answers for "best [category] in [area]" | Profile insights (planned tool), tracker export, recorded prompt set via `geo-visibility` / `geo-monitor` | `NOT AVAILABLE` for insights/local-rank; advisory for recorded AI visibility |

## Local rank and live GBP data

No configured tool provides local-pack/map-grid positions or live profile data. The Google
Business Profile integration is a **stub**: `getBusinessProfile`, `listReviews`, `getInsights` and
`createPost` are planned, not live. Report local-pack and map-grid positions as
`⚠️ NOT AVAILABLE — no local-rank tool configured`; never estimate one. Before recommending any
edit to a live profile, say that the change is manual and needs the owner's approval.
