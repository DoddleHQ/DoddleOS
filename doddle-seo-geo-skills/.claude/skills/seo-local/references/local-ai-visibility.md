# Local AI-answer visibility

AI answers reuse the same local entity signals as map and organic search: complete profile data, consistent NAP, reviews, authoritative pages, citations and accessible content. This reference adds the local-specific monitoring layer.

## 1. Source map to verify

The following reflects the 2026 playbook source and general engine behavior. Treat product partnerships and crawler names as time-sensitive; verify current documentation before making platform claims.

| Surface | Likely local sources | Local action |
|---|---|---|
| Google AI Overviews / AI Mode | Google index, GBP, ranking pages, reviews and structured content | Complete GBP, service/town pages, answer-first content, schema and reviews. |
| Ask Maps / Gemini in Maps | Business listings, profile fields, reviews and map data | Fill every factual profile field; keep reviews and hours current; monitor Ask Maps manually. |
| ChatGPT search | Search/index partners, Bing-related data, licensed local data and web content | Claim Bing Places and Yelp; allow search crawlers; keep citations and content consistent. |
| Microsoft Copilot | Bing index and Bing Places | Claim/optimize Bing Places; monitor Bing Webmaster AI reporting where available. |
| Siri / Apple Maps | Apple Business listing and Apple Maps data | Claim Apple Business and keep NAP/hours/website current. |
| Perplexity and other answer engines | Web index, citations, reviews and authoritative sources | Publish citable answers, source citations and consistent entity data. |

## 2. Local prompt matrix

Run a fixed monthly prompt set from a recorded location. Prompt results are `advisory`, not rank measurements.

Use at least:

- `best [service] in [city]`
- `top [service] near [landmark/neighborhood]`
- `[service] [city]`
- `[emergency service] near me`
- `[service] for [specific case/condition] in [city]`
- `[brand] [city]`
- competitor comparison prompts where appropriate.

For each prompt and engine, record:

| Date | Engine | Prompt | Location | Brands named | Client cited? | Sources/domains cited | Notes |
|---|---|---|---|---|---|---|---|
| | ChatGPT/Gemini/Perplexity/Copilot/Ask Maps/AI Mode | | | | yes/no/partial | | |

Do not score or average prompt samples as if they were deterministic rankings. Model output changes with account, location, time, language and model version.

## 3. What makes local AI answers more likely to use the business

1. **Direct answers on pages.** Put a concise answer at the top of each service/town/FAQ section.
2. **Consistent entity data.** Name, address, phone, hours, services, categories and areas must agree across GBP, website, schema and directories.
3. **Review content beyond Google.** Relevant Yelp, Avvo, Healthgrades, RealSelf, Zocdoc or industry profiles can influence answer sources.
4. **Complete profile fields.** The Maps AI experience can only summarize facts available in listings, attributes, services and reviews.
5. **Local “best of” and list pages.** Search the target query, identify ranking listicles, and pursue legitimate inclusion based on real credentials and local relevance.
6. **Accessible search crawlers.** Check robots.txt and security plugins for blocks on AI search crawlers such as `OAI-SearchBot`; use `geo-crawlers` and `geo-platform` for the detailed crawler/engine workflow.
7. **Citable trust content.** Author/reviewer credentials, primary sources, clear tables and factual local details make extraction safer.

## 4. What not to do

- Do not add FAQ schema solely to win FAQ rich results if current Google documentation says those rich results are no longer shown for the site/type. Visible FAQ content can still help users and AI extraction.
- Do not buy “AI ranking” packages or generate prompt-spam content.
- Do not create fake reviews or fake citations to influence AI systems.
- Do not treat one ChatGPT answer as proof of market-wide AI visibility.
- Do not block all AI bots indiscriminately; separate search/answer crawlers from training crawlers using `geo-crawlers`.

## 5. Measurement

### Website analytics

Use `geo-monitor` for GA4 AI-referral sessions and landing pages. Relevant referrers may include:

- `chatgpt.com`
- `perplexity.ai`
- `gemini.google.com`
- `copilot.microsoft.com`
- `claude.ai`

If GA4 is unavailable, mark AI referral traffic `NOT AVAILABLE`; do not infer it from prompt tests.

### Search and webmaster data

- Google Search Console: AI Mode/AI Overviews visibility may be included in broader Search performance; do not invent a split if Google does not provide one.
- Bing Webmaster Tools: check AI/chat citation or performance reports where available.
- GBP insights: track profile actions and discovery queries.
- Intake/CRM: ask whether the lead came from an AI tool and record the exact answer/source if the prospect names it.

### Monthly review

Compare:

- recorded prompt mentions;
- AI referral sessions;
- GBP actions;
- branded and non-branded GSC queries;
- calls and booked clients;
- citation/review consistency fixes completed.

The purpose is to identify whether entity and content improvements correlate with real leads, not to claim an AI rank.
