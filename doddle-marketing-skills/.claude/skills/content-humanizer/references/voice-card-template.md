# Voice Card & Experience-Slot Reference

Use this reference during Phase 2 of `content-humanizer` to capture brand voice without inventing facts.

## 1. Lightweight Voice Card Template

Ask the user for 2–3 paragraphs they already love, or fill this 6-line card:

```yaml
brand: "Brand or Author Name"
audience: "Who is reading (e.g., B2B agency founders, technical SEO leads)"
register: "warm peer | sharp operator | analytical journalist | plainspoken"
contractions: true            # use it's, don't, you'll
banned_words: ["delve", "leverage", "unlock", "game-changer", "seamless"]
signature_habits:
  - "Lead every section with the concrete answer in <= 25 words"
  - "Use real numbers or explicitly say when data is missing"
  - "Vary short 6-word sentences with longer 20-word explanations"
```

## 2. Experience-Slot Markers (Anti-Fabrication Rule)

When a draft makes a claim that needs first-hand E-E-A-T proof (per Google's Who / How / Why quality guidelines), **never invent an anecdote**. Insert one of these explicit markers:

- `[EXPERIENCE SLOT: Add 1 real metric or before/after result from a client or internal test]`
- `[EXPERIENCE SLOT: Name 1 specific failure mode or edge case you hit when doing this]`
- `[EXPERIENCE SLOT: Link or describe 1 real screenshot, workflow, or tool output]`

## 3. Citability-Safe Humanization Checklist

Before finalizing any rewrite:
- Every statistic, date, currency, percentage, and URL from the original draft is still present (`dropped_facts == 0`).
- Every H2/H3 section still opens with a clear, self-contained answer sentence (≤ 35 words) rather than a rambling story.
- Sentence-length standard deviation (`burstiness_std`) is `≥ 5.0` and `slop_score` is `≤ 15`.
