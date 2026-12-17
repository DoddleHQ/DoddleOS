---
name: content-humanizer
id: doddle.marketing.content-humanizer
version: 1.1.0
blueprint: ./blueprint.yaml
description: "Review and optimize existing content for any channel — articles, landing pages, product and service pages, emails, newsletters, and social posts — by running universal editorial sweeps (clarity, voice, benefit, proof, specificity, emotion, and risk/CTA), stripping AI slop, preserving every factual token, and optionally verifying SEO/GEO citability with dseo. Use when asked to review, optimize, rewrite, humanize, or polish a draft or page. Do NOT use when writing net-new copy from scratch (use copywriting), scoring a URL without rewriting it (use geo-citability), doing grammar-only proofreading (use copy-editing), or auditing a whole site (use seo-audit or geo-audit)."
---

# Content Review & Humanizer (2027 Edition)

Turn existing drafts and pages into credible, reader-ready content that passes both human scrutiny
and 2027 search/AI-answer quality standards. Apply the universal editorial core to every profile,
then the matching profile module. You do **not** guess whether content is working—`scripts/slop_lint.py`
measures slop, cadence, and fact preservation deterministically before and after your rewrite, and
the optional web module re-scores citability with `dseo`.

## Hard Rules

1. **Never fabricate experience or data.** Do not invent personal anecdotes, client quotes, dates, or metrics. Where first-hand proof is missing, insert `[EXPERIENCE SLOT: <specific proof needed>]` or ask the user.
2. **Preserve citability facts.** Never delete a number, percentage, date, citation, URL, or answer-first lead sentence. Every factual token in the input must survive the rewrite.
3. **Always run the deterministic linter before and after.** Never self-certify prose by eyeballing it.
4. **Match the user's language and Voice Card.** If no Voice Card is provided, default to crisp, direct, active-voice peer prose with natural contractions.
5. **Never invent commercial facts.** Do not fabricate prices, availability, credentials, reviews, guarantees, deadlines, or coverage. Missing proof becomes `[DATA NEEDED: <specific datum + source>]`.
6. **Preserve protected text.** Personalisation tokens, URLs, citations, legal/compliance copy, unsubscribe text, and required disclosures survive verbatim unless the user explicitly approves a change.

## Workflow

Execute these phases in order. Do not skip gates.

### Phase 0: Profile & Brief

Determine the profile before editing. Use `profile` when supplied; otherwise infer it from
`target_audience`, the channel, or the URL, and state the assumption.

| Profile | Typical input |
|---------|---------------|
| `article` | Blog post, guide, help/article page |
| `landing` | Homepage, landing, pricing, feature page |
| `product` | Product detail page or product description |
| `service` / `local` | Service, location, or service-area page |
| `email` / `newsletter` | Email, newsletter, LinkedIn newsletter |
| `social` | Social post or short-form draft |

Confirm the goal and desired reader action. If either is missing and the run is interactive,
**STOP once** and ask at most 3 tight questions. If one-shot, infer conservatively, label the
assumption in the review report, and continue.

Read `references/review-matrix.md` for the universal sweeps, profile modules, and web-module rules.

### Phase 1: Baseline Lint & Fact Inventory (Deterministic Gate)

Run `scripts/slop_lint.py` on the input draft (save inline text to a temp file if needed):

```bash
python3 scripts/slop_lint.py <draft.md> --json
```

Record the baseline `slop_score` (0–100, lower is better), `burstiness_std`, `lexical_hits`, `syntactic_hits`, and `vague_claims`.

### Phase 2: Universal Review, Voice & Evidence Check

Read `references/voice-card-template.md` if the user wants to define or apply a brand voice, and
`references/review-matrix.md` for the seven universal sweeps.

1. Check if the user supplied a **Voice Card** or 2–3 sample paragraphs. If yes, extract 3 concrete rules (sentence cadence, formality, banned phrases).
2. Run the universal sweeps from the review matrix: **clarity → voice/tone → so-what → prove-it → specificity → emotion → zero-risk/CTA**. Record each material finding with severity, location, and evidence class.
3. Identify up to **3 generic claims** flagged in `vague_claims` or lacking first-hand proof.
   - If the user is interactive and wants a publish-ready piece, **STOP once** and ask up to 3 tight questions for real numbers, constraints, or examples.
   - If the user asked for a one-shot rewrite, proceed and place explicit `[EXPERIENCE SLOT: ...]` or `[DATA NEEDED: ...]` markers inline.

### Phase 3: Profile & Web Review (Conditional)

Apply the matching profile module from `references/review-matrix.md`:

- `article`: intent match, answer-first sections, self-contained passages, evidence density.
- `landing`: one audience/offer/action, proof near claims, objection handling before the CTA.
- `product`: identity, variants, supplied price/availability, trust and policy facts only.
- `service` / `local`: service clarity, area served, credentials/NAP only when supplied, booking/contact path.
- `email` / `newsletter`: one action, subject/body promise match, protected tokens and compliance text preserved.
- `social`: hook, channel-native length, one CTA, no invented results.

**Web module — only when `url` is supplied or the goal includes search/AI-answer performance.**
Run before rewriting when possible:

```bash
dseo citability <url-or-file> --json
dseo score <url> --json
```

Also run the skill-local RAG check on a local draft when available:

```bash
python3 scripts/rag_window_check.py <file> --entity "<subject>" --json
```

Read `scores.composite`/`scores.tier`, `signals[]`, `completeness.missing`, and ranked
`findings[]`; apply the `seo-onpage` checks (indexability, title/meta targets from
`detail.target`, exactly one H1, canonical, intent/format) as `live`/`advisory` as appropriate.
If `dseo` is unavailable, mark the web module
`⚠️ NOT AVAILABLE — dseo not installed` and continue with the universal core. Never estimate a score.
If the user wanted scoring only with no rewrite, stop and hand off to `geo-citability`.

### Phase 4: Rewrite

Rewrite the draft following these exact rules:

1. **Apply the review findings:** Fix every material universal-sweep and profile-module finding,
   in priority order. Keep the core message and author's intent.
2. **Kill lexical & syntactic slop:** Remove every phrase flagged in `lexical_hits` and `syntactic_hits` (binary `Not X. But Y.` crutches, throat-clearing openers, em-dash overuse, consecutive bold-label bullet streaks).
3. **Fix cadence (burstiness):** Break uniform 15–20 word sentence chains. Mix short 5–9 word punches with 18–26 word explanatory sentences so `burstiness_std >= 5.5`.
4. **Sharpen verbs & cut hedges:** Replace passive voice and weak hedges (`can help to`, `it is worth noting that`) with direct active verbs.
5. **Keep answer-first leads & facts intact:** Do not bury the lead of any section under narrative fluff; preserve all numbers, units, dates, prices, and source links for `geo-citability`.

### Phase 5: Post-Rewrite Verification (Hard Gate)

Run the linter in comparison mode to verify **both** slop reduction and fact preservation:

```bash
python3 scripts/slop_lint.py <rewritten.md> --compare <draft.md> --json
```

If the web module ran on a **local file**, re-run the same `dseo` citability/score commands on the
rewritten file and report the measured before → after delta. If the source was a live URL and the
edits were only proposed, label the web advice `advisory` and do not claim a score improvement.

**STOP and revise if any applicable gate fails:**
- `slop_score > 15` (target ≤ 15; or at least 60% reduction from baseline).
- `dropped_facts` is non-empty (restore any missing numbers, percentages, prices, or URLs).
- `burstiness_std < 5.0` on drafts with ≥ 6 sentences.
- A material universal/profile finding remains unresolved and unflagged.
- Web module ran on a local file and the citability composite regressed.
- Any invented anecdote, metric, price, credential, review, guarantee, or deadline appears.

### Phase 6: Deliver Output

Return in this exact order:

1. **Review report:** Profile/goal assumed, findings by sweep/module with severity and evidence class.
2. **Scorecard (1 compact table):** Baseline vs. Final `slop_score`, `burstiness_std`, tells removed, `dropped_facts` count (`0`), and verified citability delta when the web module ran on a local file.
3. **Optimized Draft:** The single best publish-ready version (never multiple unrequested variants).
4. **Change log:** Material edits grouped by sweep/module, with before → after where useful.
5. **Experience/Data Slots (if any):** Bulleted list of `[EXPERIENCE SLOT]` and `[DATA NEEDED]` markers still awaiting real proof or supplied facts.

## Inputs

| Input | Type | Required | Description |
|-------|------|----------|-------------|
| draft | string | yes* | Draft text or file path to review and optimize (*required unless `url` is supplied) |
| url | string | no | Live page URL to review; enables the web/SEO/GEO module |
| profile | string | no | `article`, `landing`, `product`, `service`/`local`, `email`/`newsletter`, or `social`; inferred and labelled when omitted |
| goal | string | no | Business/reader outcome and desired action |
| voice_card | string | no | Optional brand voice rules or 2–3 writing samples |
| target_audience | string | no | Intended reader and channel (blog, landing page, LinkedIn, newsletter) |
| target_query | string | no | Primary query for the web module / fan-out check |
| entity | string | no | Primary brand/topic/entity name for RAG-chunk anchoring |

## Outputs

| Output | Type | Description |
|--------|------|-------------|
| humanized_draft | markdown | Optimized, citability-safe, slop-free rewritten draft |
| lint_report | json | Before/after `slop_lint.py` metrics and fact-preservation check |
| review_report | markdown | Profile, findings by sweep/module with severity and evidence class, assumptions, and missing sources |
| change_log | markdown | Material edits grouped by sweep/profile module, with before → after where useful |

## Related Skills

- `geo-citability` — score-only URL citability, or passage rewrites without full editorial review
- `seo-onpage` — intent, title/meta, headings, and SERP format for a web page
- `copy-editing` — deeper line-level grammar, clarity, and structure editing
- `copywriting` — net-new conversion copy from scratch
- `content-strategy` — pillars, coverage ledger, and calendar planning (not existing-draft review)
