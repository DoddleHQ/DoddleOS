# Local page template and schema detail

Detailed build reference for `local-pages`. Keep the main `SKILL.md` workflow concise; use this when drafting or reviewing the page itself.

## 1. Page identity and URL formula

For a service×town page, align the primary phrase across:

- meta title;
- H1;
- meta description;
- URL/slug;
- first paragraph;
- image alt text where factual;
- visible CTA.

Pattern:

```text
Title: [Service] in [Town] | [Business Name]
H1: [Town] [Service]
Meta description: [Service] in [Town] for [buyer need]. [True proof/availability]. [CTA].
URL: /[service]-[town]/
```

Use one primary URL per service×town cluster. Avoid deep URL nesting unless the CMS and existing URL structure require it.

## 2. Page template

| Block | Best Practice |
|-------|---------------|
| **H1/intro** | `[Service] in [Town]`; direct answer in the first paragraph; state who the service is for. |
| **Local detail** | Neighborhoods, landmarks, parking/access, distance from the office, local process, courthouse/permit/rule context, or common front-desk questions. |
| **Services/scope** | What is included, what is not, service-specific process and realistic price/coverage information where published. |
| **Proof** | Town-relevant reviews, case examples, photos, provider bio, certifications, before/after with consent, or local work examples. |
| **Map + NAP** | Embedded map where appropriate, full canonical NAP, directions link and click-to-call. |
| **FAQ** | 4–6 real local/service questions with visible answers. Add FAQ schema only if current rich-result policy and validation support it; do not add it solely to chase deprecated dropdowns. |
| **CTA** | Call, booking and/or quote form above the fold and at the bottom; keep forms short. |
| **Internal links** | Link to the main service page, related services, nearby towns and relevant provider/bio pages. |

Pages should be long enough to answer the intent completely—often 600–1,000+ words for competitive services—but do not pad. A short page with genuine local proof can outperform a long city-swapped template.

## 3. Local uniqueness test

A page fails if a stranger could paste it onto a competitor's site and change only the town name.

Add town-specific evidence such as:

- local neighborhoods and subdivisions;
- approximate drive time and parking/transit access;
- local landmarks or recognizable routes;
- courthouses, filing offices, permit rules or inspection processes;
- local weather/home-system issues for home services;
- common treatment/access questions for clinics;
- town-specific reviews or jobs/cases where permitted;
- local regulations, fees or timing only when verified.

For med spas/clinics, replace legal/civic details with travel access, parking, appointment process, treatment suitability and common patient questions.

## 4. Service-area and hybrid pages

| Element | Best Practice |
|---------|---------------|
| **Coverage list** | Primary city plus genuinely served nearby towns with useful context, not a long keyword list. |
| **SAB hygiene** | No fake addresses, PO boxes or virtual offices presented as staffed locations; follow GBP address-hiding rules. |
| **Uniqueness** | Each page must stand alone with local logistics, proof and service context. |
| **No doorway pages** | Do not publish near-duplicate pages whose only difference is the town name. |
| **Service-area alignment** | Add a town to GBP service areas only when the business genuinely serves it. |

## 5. NAP and citations

| Element | Best Practice |
|---------|---------------|
| **Canonical NAP** | Identical name/address/phone across website, GBP, schema and citations, including suite/unit. |
| **Phone choice** | Use the canonical business number in NAP/schema; call-tracking numbers can be used for conversion attribution but should not replace canonical NAP. |
| **Footer NAP** | One canonical NAP per physical location, linked to the correct location page. |
| **Citations** | Cover Apple, Bing, Yelp, Facebook and relevant vertical directories; use the `seo-local` citation-sources reference. |
| **Duplicates** | Resolve duplicate listings before scaling location pages. |

## 6. LocalBusiness schema

Use the most specific valid subtype that fits:

- law: `LegalService`;
- medical/dental: `MedicalClinic`, `Physician`, `Dentist` or another precise subtype;
- med spa/beauty: `MedicalBusiness` or `HealthAndBeautyBusiness` where appropriate;
- home services: `Plumber`, `Electrician`, `HVACBusiness`, `GeneralContractor`, etc.;
- restaurant/store: the matching food/retail subtype;
- otherwise: `LocalBusiness`.

Property requirements in the DoddleOS checker:

- **Required/error:** `name`, `address`.
- **Recommended/warning:** `telephone`, `geo`, `openingHoursSpecification`, `priceRange`, `sameAs`, `areaServed`.
- Also include `url`, and use `image`, `priceRange`, `hasMap`, `department` or `parentOrganization` where factually appropriate.

For multiple offices, use one location-specific schema node per location page and an `Organization`/`LocalBusiness` hub relationship where the site architecture supports it. Validate with `dseo schema`, Rich Results Test and GSC enhancements. The checker validates presence, not value correctness.

For online-only products, use `Product`/`Offer` schema via `seo-ecommerce`, not a fake `LocalBusiness`.

## 7. Internal linking

- Keep important pages within roughly three clicks of the homepage.
- Put core services in the main navigation.
- Service hub → all town variants; town page → main service page and nearby towns.
- Use natural anchors such as `[Service] in [Town]`; avoid repeated exact-match footer spam.
- Add breadcrumbs and `BreadcrumbList` where the site structure supports them.
- Point the GBP website link to the most relevant location/service page, not always the homepage.

## 8. Mobile conversion

Coordinate with `local-booking` for:

- tap-to-call phone number;
- sticky call/quote CTA where appropriate;
- short name/phone/service/form;
- booking button for appointment businesses;
- above-the-fold proof;
- fast mobile load and no intrusive autoplay.

## 9. Town-level tracking

After publication:

- check indexing and GSC queries/pages;
- compare impressions, clicks and average position by page;
- use a consistent grid scan for the towns built, if a grid export is available;
- track calls, forms and bookings per page where analytics/call tracking supports it;
- allow several Google re-evaluation cycles—often 2–4 weeks per cycle—before judging a new page;
- rewrite pages with impressions but no clicks, and investigate pages with no impressions for indexability/doorway issues.
