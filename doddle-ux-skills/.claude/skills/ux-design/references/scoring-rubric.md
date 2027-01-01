# UX Slop and Readiness Scorecard

Use this optional score only when the user asks for a score, comparison, or follow-up. It is a structured heuristic, not a measured usability metric. Do not present it as user research.

## Six dimensions

Score each dimension from **0 to 4**. Every score needs a reason tied to evidence.

| Dimension | Question | 0 | 4 |
|---|---|---|---|
| **Task path** | Can users complete the top task quickly with controls where expected and nothing blocking? | Core task blocked or interrupted | Direct, efficient, thumb/keyboard reachable, uninterrupted |
| **Truth** | Do labels, numbers, states, and claims match reality? | Invented data or errors shown as empty/success | Every number/state is real, sourced, and clearly labeled |
| **Native fit** | Does it respect platform navigation, gestures, controls, safe areas, URLs, and back behavior? | Website-in-phone or web page that breaks the web | Platform conventions feel natural and intentional |
| **States and input** | Are loading, empty, error, offline, pressed, focus, keyboard, and form states handled? | Happy path only | Complete, recoverable states across input methods |
| **Access** | Can users with keyboard, screen reader, zoom, large text, or contrast needs use it? | Core flow unusable for assistive/keyboard users | Labeled, ordered, visible focus, scales cleanly |
| **Specificity** | Does it look like this product rather than an old/new template? | Generic generated tells throughout | Built from the product's content, users, brand, and signature |

Total: **24 points**.

## Bands

| Score | Band | Meaning |
|---:|---|---|
| 21–24 | **Discharged** | Healthy; only minor polish remains |
| 16–20 | **Outpatient** | Good foundation; address weak dimensions |
| 11–15 | **Admitted** | Significant UX/UI work required |
| 0–10 | **Intensive care** | Start with blockers, truthfulness, and task path |

## Evidence modifiers

- If review is code-only, prefix Native fit, States/input, and Access scores with `~` because runtime behavior was not observed.
- If screenshots only, do not score keyboard, screen reader, or performance as verified.
- If a detector was run, use its output as supporting evidence but still verify context.
- If analytics/usability tests exist, they can override heuristic assumptions with observed behavior.
- Performance is **not** included in the 24-point score. Report it separately as `Not profiled` unless measured.

## Score line format

```text
Score: 17/24 Outpatient
Task path 3 · Truth 4 · Native fit ~2 · States 2 · Access ~2 · Specificity 4
```

Explain the lowest dimension first.

## Follow-up delta

For repeated visits:

```text
Score: 12/24 -> 19/24 (+7)
Task path 2 -> 3
Truth 3 -> 4
Native fit 1 -> 3
States 1 -> 3
Access 2 -> 3
Specificity 3 -> 3
```

Only count a dimension as improved when the current artifact verifies the change. A detector finding disappearing after code changes is evidence for static issues; runtime issues still require runtime verification.

## When not to score

- The user asked for a wireframe or usability plan rather than an audit.
- The artifact is only a vague idea with no screen/code.
- Evidence is too incomplete to distinguish a missing screen from a missing artifact.
- The request is a single accessibility or form issue; use severity findings instead of an aggregate score.
