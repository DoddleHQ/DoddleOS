---
name: content-humanizer
id: doddle.marketing.content-humanizer
version: 1.0.0
blueprint: ./blueprint.yaml
description: "Humanize AI-assisted drafts for 2027 search and reader quality by stripping structural AI slop, varying sentence cadence, applying a brand Voice Card, and inserting real experience slots without losing factual citability. Use when polishing AI-generated articles, landing pages, newsletters, or LinkedIn posts, removing robotic phrasing, or fixing low sentence burstiness. Do NOT use when writing net-new copy from scratch (use copywriting), scoring AI search citability of a URL (use geo-citability), or doing grammar-only proofreading (use copy-editing)."
---

# Content Humanizer (2027 Edition)

Turn AI-assisted drafts into credible, human-voiced content that passes both reader scrutiny and 2027 search/AI-answer quality standards. You do **not** guess whether a draft sounds robotic—`scripts/slop_lint.py` measures it deterministically before and after your rewrite.

## Hard Rules

1. **Never fabricate experience or data.** Do not invent personal anecdotes, client quotes, dates, or metrics. Where first-hand proof is missing, insert `[EXPERIENCE SLOT: <specific proof needed>]` or ask the user.
2. **Preserve citability facts.** Never delete a number, percentage, date, citation, URL, or answer-first lead sentence. Every factual token in the input must survive the rewrite.
3. **Always run the deterministic linter before and after.** Never self-certify prose by eyeballing it.
4. **Match the user's language and Voice Card.** If no Voice Card is provided, default to crisp, direct, active-voice peer prose with natural contractions.

## Workflow

Execute these 5 phases in order. Do not skip gates.

### Phase 1: Baseline Lint (Deterministic Gate)

Run `scripts/slop_lint.py` on the input draft (save inline text to a temp file if needed):

```bash
python3 scripts/slop_lint.py <draft.md> --json
```

Record the baseline `slop_score` (0–100, lower is better), `burstiness_std`, `lexical_hits`, `syntactic_hits`, and `vague_claims`.

### Phase 2: Voice & Experience Check

Read `references/voice-card-template.md` if the user wants to define or apply a brand voice.

1. Check if the user supplied a **Voice Card** or 2–3 sample paragraphs. If yes, extract 3 concrete rules (sentence cadence, formality, banned phrases).
2. Identify up to **3 generic claims** flagged in `vague_claims` or lacking first-hand proof.
   - If the user is interactive and wants a publish-ready piece, **STOP once** and ask up to 3 tight questions for real numbers, constraints, or examples.
   - If the user asked for a one-shot rewrite, proceed and place explicit `[EXPERIENCE SLOT: ...]` markers inline.

### Phase 3: Citability-Safe Rewrite

Rewrite the draft following these exact rules:

1. **Kill lexical & syntactic slop:** Remove every phrase flagged in `lexical_hits` and `syntactic_hits` (binary `Not X. But Y.` crutches, throat-clearing openers, em-dash overuse, consecutive bold-label bullet streaks).
2. **Fix cadence (burstiness):** Break uniform 15–20 word sentence chains. Mix short 5–9 word punches with 18–26 word explanatory sentences so `burstiness_std >= 5.5`.
3. **Sharpen verbs & cut hedges:** Replace passive voice and weak hedges (`can help to`, `it is worth noting that`) with direct active verbs.
4. **Keep answer-first leads & facts intact:** Do not bury the lead of any section under narrative fluff; preserve all numbers, units, dates, and source links for `geo-citability`.

### Phase 4: Post-Rewrite Verification (Hard Gate)

Run the linter in comparison mode to verify **both** slop reduction and fact preservation:

```bash
python3 scripts/slop_lint.py <rewritten.md> --compare <draft.md> --json
```

**STOP and revise if any of these fail:**
- `slop_score > 15` (target ≤ 15; or at least 60% reduction from baseline).
- `dropped_facts` is non-empty (restore any missing numbers, percentages, or URLs).
- `burstiness_std < 5.0` on drafts with ≥ 6 sentences.

### Phase 5: Deliver Output

Return in this exact order:

1. **Scorecard (1 compact table):** Baseline vs. Final `slop_score`, `burstiness_std`, tells removed, and `dropped_facts` count (`0`).
2. **Humanized Draft:** The single best publish-ready version (never multiple unrequested variants).
3. **Experience Slots (if any):** Bulleted list of `[EXPERIENCE SLOT]` markers still awaiting the author's real proof.

## Inputs

| Input | Type | Required | Description |
|-------|------|----------|-------------|
| draft | string | yes | Draft text or file path to humanize |
| voice_card | string | no | Optional brand voice rules or 2–3 writing samples |
| target_audience | string | no | Intended reader and channel (blog, landing page, LinkedIn, newsletter) |

## Outputs

| Output | Type | Description |
|--------|------|-------------|
| humanized_draft | markdown | Citability-safe, slop-free rewritten draft |
| lint_report | json | Before/after `slop_lint.py` metrics and fact-preservation check |

## Related Skills

- `geo-citability` — run before or after to verify passage-level AI search citability
- `copy-editing` — line-level grammar, clarity, and structure editing
- `copywriting` — net-new conversion copy from scratch
