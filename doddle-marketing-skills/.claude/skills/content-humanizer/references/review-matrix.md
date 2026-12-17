# Content review matrix

Read during Phase 2/3 of `content-humanizer`. The universal core always applies. A profile module
applies only when the `profile` input (or the draft's obvious channel) calls for it. The web module
applies only when a URL is supplied or the goal includes search/AI-answer performance.

Record every finding with: sweep or module, severity, the exact text/location, the edit made, and
the evidence class (`deterministic`, `live`, `advisory`, or `not available`). Never invent a fact
to satisfy a check.

## Universal core — seven sweeps

Run these on every profile. Adapt depth to length: a social post gets a pass, not a chapter-by-chapter audit.

| Sweep | Question it answers | Fix pattern | Gate / evidence |
|-------|--------------------|-------------|-----------------|
| 1. Clarity | Can the reader understand each sentence on first read? | Shorten overloaded sentences, resolve pronouns, explain unavoidable jargon, one idea per sentence/paragraph | `advisory`; readability is manual |
| 2. Voice & tone | Does it sound like one author in one register? | Apply the Voice Card; remove banned words, throat-clearing, corporate filler | Voice Card or samples; `slop_lint.py` for structural tells |
| 3. So what | Does every claim connect to a reader benefit or consequence? | Add the missing “which means …” bridge; cut features with no reader outcome | `advisory` |
| 4. Prove it | Is each material claim supported nearby? | Keep attributed stats/testimonials/cases; soften or flag unsupported superlatives | `[EXPERIENCE SLOT]` / `[DATA NEEDED]` when proof is absent; never fabricate |
| 5. Specificity | Is it concrete enough to believe and act on? | Replace vague words with the supplied number, timeframe, example or constraint | Numbers must come from the source; `slop_lint.py` flags vague superlatives |
| 6. Emotion | Does it feel relevant without manipulation? | Name the real pain/desired change in the reader's language; remove hype | `advisory`; authenticity over intensity |
| 7. Zero risk | Can the reader take the next step without friction? | Answer the obvious objection near the CTA, state the next step and any real guarantee/trial/terms | Only state guarantees/terms present in the source |

Cadence runs across all sweeps: vary sentence length (`burstiness_std` target ≥ 5.0 on drafts with
≥ 6 sentences), remove lexical/syntactic slop hits, and preserve every factual token (numbers,
percentages, currencies, dates, units, citations, URLs, named entities, answer-first leads).

## Profile modules

Apply the matching module after the universal core. Skip a check the source does not support and
mark it `not available` instead of guessing.

### Article / guide / blog (`article`)

- Intent match: does the opening answer the query/task the title promises?
- Answer-first sections; self-contained passages that name the entity instead of dangling pronouns.
- Headings answer sub-questions; lists/tables only where they genuinely aid scanning.
- Evidence density: at least one verifiable datum per substantive passage where claimed.
- Freshness/attribution when published on the web: byline, dates, sources — flag if absent.

### Landing page (`landing`)

- One audience, one primary offer, one desired action.
- Hero states outcome + for whom + proof or differentiator without forcing a scroll.
- Benefit-led proof near claims; objections answered before the CTA.
- CTA is specific and repeated only where earned; no invented guarantees, discounts or deadlines.

### Product page (`product`)

- Product identity, key benefit, variants/options and what's included must be unambiguous.
- Price, compare-at price, availability, shipping and returns **only** if present in the source.
- Image/alt and schema are web-module items; never invent specifications, stock or ratings.
- Trust signals must be real (named warranty, policy, support route) — no fabricated reviews.

### Service / local page (`service`, `local`)

- Service, area served, who it is for, and how to book/contact must be explicit.
- Credentials, licences, reviews and coverage claims only when supplied; never invent them.
- NAP (name/address/phone) must match the supplied canonical details exactly — if none supplied,
  flag `NOT AVAILABLE` rather than normalising from memory.
- Local intent and `LocalBusiness` markup are web-module checks (`seo-local` / `seo-schema`).

### Email / newsletter (`email`, `newsletter`)

- One primary action; subject/preview promise matches the body.
- Personalisation tokens, links, unsubscribe/compliance text and required disclosures are preserved
  verbatim — never rewrite legal/compliance copy for style.
- Scannable structure; the ask appears early enough to act on.

### Social post (`social`)

- Hook earns attention without clickbait the body cannot honour.
- Channel-native length/format; one idea, one CTA.
- Hashtags/link placement follow the channel; factual tokens still preserved.
- No engagement bait, invented results or undisclosed advertising claims.

## Web module (only when `url` or search goal is supplied)

Run before rewriting when possible, and again on the rewritten local file:

```bash
dseo citability <url-or-file> --json
dseo score <url> --json
python3 scripts/rag_window_check.py <file> --entity "<subject>" --json   # geo-citability skill script, if installed
```

Then apply the `seo-onpage` checks from the toolkit envelope: indexability first, then title
(15–65 chars), meta description (50–165 chars), exactly one H1, canonical, intent/format match.
Quote `detail.target` ranges; never invent pixel widths or volumes.

Routing rules:

- **Score only, no rewrite requested** → stop and use `geo-citability`.
- **Live URL, edits proposed but not applied** → label citability/on-page advice `advisory`; the
  next command is the re-score after publishing.
- **Local file edited here** → re-run and report the verified before → after delta.
- **Toolkit unavailable** → mark the web module `⚠️ NOT AVAILABLE — dseo not installed` and
  continue with the universal core. Never estimate a score.

## Verification gates (Phase 4)

STOP and revise if any applicable gate fails:

| Gate | Pass condition |
|------|----------------|
| Slop | `slop_score ≤ 15`, or ≥ 60% reduction from baseline |
| Fact preservation | `dropped_facts` empty |
| Cadence | `burstiness_std ≥ 5.0` when the draft has ≥ 6 sentences |
| Universal sweeps | no unresolved clarity/proof/CTA blocker left unflagged |
| Web module (when run) | citability composite does not regress; ideally improves — report the measured delta, never a hoped one |
| Fabrication | no invented anecdote, metric, price, credential, review, guarantee or deadline; missing proof is a slot |
