# Evidence and Severity Contract

Use this reference for every UX finding. A strong opinion without evidence is advisory, not an audit result.

## Evidence classes

| Class | Use when | Examples |
|---|---|---|
| `observed` | The reviewer directly sees or performs the behavior in this session | Browser screenshot, keyboard traversal, click test, screen-reader output, viewport resize |
| `code-inspection` | Source/markup/CSS/JS reveals the condition, but runtime was not exercised | Missing label in JSX, no focus trap in dialog code, `:hover`-only control |
| `deterministic` | A script or validated tool computes the result | Contrast script, HTML validator, axe/Lighthouse/Playwright run in-session |
| `user-supplied` | The user provides an export, recording, screenshot, analytics report, or test result | Hotjar recording, axe JSON, GA4 funnel, Figma screenshot, support tickets |
| `advisory` | Design judgement based on description or a static artifact | “This navigation may be too broad” from a text sitemap |
| `NOT AVAILABLE` | The needed evidence cannot be obtained | No URL, no code, no browser tool, no analytics access |

Do not upgrade `advisory` to `observed` because a pattern is common.

## Artifact limits

| Artifact | Can support | Cannot prove alone |
|---|---|---|
| Screenshot | Layout, hierarchy, visible labels, spacing, alignment | Contrast ratio, keyboard order, screen-reader semantics, performance |
| Figma/image | Intended layout, states if shown, visual hierarchy | Implemented behavior, focus management, responsive reflow |
| HTML/CSS/JS | Semantics, labels, handlers, responsive rules, state logic | Real browser rendering unless run |
| Video/recording | User path, hesitation, visible errors, timing | All users' behavior or root cause without notes |
| Analytics | Where users drop off or click | Why they dropped off |
| Heatmap | Aggregate click/scroll patterns | Intent, accessibility, task success |
| Accessibility export | Tool-detected violations | Full WCAG compliance; manual checks remain necessary |

## Finding schema

Each finding must contain:

```json
{
  "id": "UX-001",
  "severity": "Blocker|Critical|High|Medium|Low|Nit",
  "evidence_class": "observed|code-inspection|user-supplied|deterministic|advisory|NOT AVAILABLE",
  "surface": "Checkout / Mobile nav / Settings modal",
  "observation": "What is present or absent, without interpretation",
  "user_impact": "Which task fails or becomes harder",
  "principle": "Usability, accessibility, IA, feedback, consistency, etc.",
  "fix": "Concrete design or implementation change",
  "evidence": "Screenshot, selector, file:line, export, or prompt observation",
  "verification": "How to confirm the fix",
  "effort": "S|M|L",
  "owner": "Design|Frontend|Content|Product|QA"
}
```

## Severity rubric

### Blocker

- Primary task cannot be completed.
- User can lose data, submit an irreversible action by accident, or be trapped.
- Keyboard or screen-reader users cannot complete a core flow.
- Critical content is clipped or unusable at a supported viewport.

### Critical

- Core path has major friction, confusion, repeated errors, or no recovery.
- Important state is invisible or misleading.
- A common mobile/touch/accessibility condition blocks many users.

### High

- Task is possible but slow, error-prone, or inconsistent.
- Labels, hierarchy, feedback, or navigation cause predictable mistakes.
- WCAG-oriented issue likely affects assistive users but does not fully block the flow.

### Medium

- Noticeable friction, inconsistency, or polish gap with a workaround.
- Missing edge state, weak empty state, or unclear helper text.

### Low

- Minor visual, copy, alignment, or consistency issue.

### Nit

- Preference-level craft detail. Do not use Nits to block release.

## Report order

1. Verdict and scope.
2. Blockers.
3. Critical/High findings.
4. Medium/Low/Nit grouped by theme.
5. What is working.
6. Proposed flow/wireframe/state changes.
7. Validation plan.
8. Missing evidence.

## Verdict rules

- **Ship:** no Blocker/Critical; High issues are documented and accepted.
- **Ship after fixes:** no Blocker, but Critical/High issues should be resolved first.
- **Needs redesign:** task structure, IA, or flow causes repeated failure and local patches would create more inconsistency.

Do not give a numeric UX score unless a deterministic rubric and its inputs are supplied.
