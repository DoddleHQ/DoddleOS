# 2027 Single-Page Citability Playbook

Extends `references/signals.md` and `references/remediation.md` with 2027 retrieval, RAG-chunking, and query fan-out rules.

## 1. RAG-Window Survival (~180-Word Chunks)

AI answer engines (ChatGPT Search, Perplexity, Gemini, Claude) retrieve passages in ~150–300 token windows, not whole pages. A passage fails retrieval if it depends on context outside its window:

- **Entity anchoring:** Name the subject/product/standard explicitly in the opening sentence of every section (and every ~180 words). Never start a key passage with *"It"*, *"This approach"*, or *"They"*.
- **40–60 word answer blocks:** Aim for at least one crisp 40–60 word paragraph per H2 that directly answers the heading's question with a verifiable fact, constraint, or threshold.
- **Standalone tables & lists:** Include the entity name in the table caption or first column so a lifted table row still makes sense without the page title.

## 2. Query Fan-Out Coverage

When a user asks an AI engine one question, the engine fans out into 3–6 sub-queries. If `target_query` is provided, verify the page answers the high-probability follow-ups in liftable blocks:

| Sub-Query Angle | What AI Engines Look For |
| :--- | :--- |
| **Direct definition / verdict** | 1-sentence answer in the first 35 words under H1/H2 |
| **Numbers, pricing, or thresholds** | Concrete figures with units, currency, or dates (never vague "affordable" or "fast") |
| **Trade-offs & constraints** | When it works vs. when it fails or does not apply |
| **Comparison vs. alternative** | Explicit side-by-side criteria against the #1 alternative |

## 3. Attributable vs. Decorative Numbers

- **Decorative (weak):** *"7 tips to improve SEO"*, *"3 easy steps"*
- **Attributable (citable):** *"Pages with server-rendered HTML loaded 1.4s faster on 4G (WebPageTest, 2026)"*
- If the source page lacks real proof, insert `[DATA NEEDED: <metric + primary source>]`. Never invent benchmarks.

## 4. Page-Level AI Crawler & Rendering Parity

Before rewriting copy, verify from the `dseo` envelope that:
- `extractability` is measured and healthy (primary answer text is in server-rendered HTML, not hidden behind client-side hydration or tabs).
- AI search bots (`OAI-SearchBot`, `PerplexityBot`, `Google-Extended`, `ClaudeBot`) are not blocked by `robots.txt` or `noindex`/`nosnippet` meta tags.

## 5. Pairing with `content-humanizer`

After `geo-citability` rewrites pass `dseo citability` re-scoring, run `content-humanizer` (`slop_lint.py --compare`) so the upgraded passages read like natural human expertise while preserving 100% of numbers, dates, and URLs.
