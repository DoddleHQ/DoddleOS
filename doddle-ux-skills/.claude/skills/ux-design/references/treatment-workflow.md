# Treatment Workflow

Use this when the user asks to **fix, treat, polish, redesign, unslop, or make the UI feel native/designed**. For diagnosis only, use `heuristic-review.md` and `ai-slop-tells.md`; do not edit unless the user asked for changes.

## 1. Read project memory first

If `.ux-design/chart.md` exists, read:

- platforms and stack;
- top tasks;
- users/context;
- brand decisions;
- accepted waivers;
- off-limits controls/URLs/flows;
- previous visits.

If only `.unslop-anything/chart.md` exists, read it as upstream project context. Do not modify it unless the user is also using the upstream tool.

If no chart exists, infer what is safe from code and offer to create `.ux-design/chart.md` at the end.

## 2. Classify the case

| Class | Signs | Action |
|---|---|---|
| **Healthy** | Top task works, states are complete, visual system is consistent, product identity is clear | Say it is healthy; offer optional refinements; do not redesign |
| **Light** | Local tells, inconsistent spacing, weak states, generic components, but IA/flow works | List intended fixes and proceed if the user already asked for treatment |
| **Heavy** | Task path blocked, navigation wrong, platform mismatch, pervasive template look, missing states, major IA confusion | Present diagnosis and a five-line direction; wait for approval before broad edits unless the user explicitly granted it |

## 3. Five-line direction for heavy changes

Write these before editing:

1. **Product:** what it does and for whom, in one plain sentence.
2. **Use context:** one-handed mobile, desk all day, kitchen/wet hands, occasional admin task, etc. This sets density, target size, and contrast.
3. **Character:** two or three concrete words, such as `exact, calm, a little dry` or `quick, friendly, high-contrast`. Do not use only “clean, modern, minimal, premium.”
4. **Bright spot:** the one or two places where color/care should appear, chosen from content: overdue state, key chart, food photo, primary action.
5. **Signature:** one small product-specific detail used consistently—not five decorative ideas.

Respect a real brand. If the purple gradient, font, or icon style is documented as brand, it is a constraint, not a slop finding.

## 4. Protect existing wiring

Before editing a flow, inventory:

- routes/URLs;
- links and navigation targets;
- form fields and names;
- event handlers;
- test IDs;
- component IDs;
- analytics events;
- API calls and data fields.

Do not change business logic, data flow, analytics, routes, or frequently used controls without explicit approval. If the upstream `unslop-anything record` command is available and the user wants stronger protection, it can snapshot wiring; otherwise create a manual wiring inventory in the report.

After treatment, verify that every protected link/field/handler/route still exists or was intentionally migrated.

## 5. Fix order

Fix shared foundations before screens:

1. **Tokens:** color roles, type scale, spacing, radius, elevation, motion.
2. **Shared components:** buttons, inputs, list rows, cards, headers, dialogs, empty/error states.
3. **Screens:** Critical → High → Medium/Low.
4. **Ask-first items:** navigation, visual identity, monetization, moved controls, new dependencies.

For visual passes within a screen:

1. spacing and grouping;
2. color and semantic state;
3. icons;
4. copy;
5. typography;
6. layout and hierarchy;
7. states and accessibility details;
8. motion.

## 6. Delete-first fix ladder

When a problem needs code, choose the first workable rung:

1. **Delete** unnecessary container, decoration, caption, duplicate button, or wrapper.
2. **Use the platform element:** real button/link/dialog/select/tab/list/sheet.
3. **Reuse an existing token or component.**
4. **Correct the value:** label, color, spacing, state, or handler.
5. **Add a new token/component/wrapper only if needed.**

A fix that adds code where deletion would solve the problem is itself a finding.

## 7. Treatment rules

- Remove cards/borders/tints before adding more.
- Prefer lists over stacks of cards for repeated data.
- Give color a job: selected, overdue, error, success, destructive—not decoration.
- Keep one primary action per screen/section.
- Use native navigation patterns unless there is a tested product reason.
- Preserve the brand color/type; do not replace one generic palette with another.
- Match density to task frequency.
- Do not invent metrics, quotes, logos, testimonials, or data.
- Mark placeholder content as placeholder.
- Keep diffs limited to approved screens and required shared components.
- Fix copy in its source/CMS/translation file.

## 8. Rewritten copy list

At the end, list every changed string:

```text
- path/to/file:line "Old copy" -> "New copy" (reason/tell)
```

This lets the owner verify that the UI did not make claims the product cannot support.

## 9. Verification

For every changed screen:

- run the app or inspect the rendered result when possible;
- test light/dark mode if supported;
- test narrow/wide viewports and 200% zoom;
- test largest text size on mobile;
- tab through every changed control;
- test valid/invalid forms and error recovery;
- verify loading/empty/error/success/disabled states;
- run the detector again if used;
- check protected wiring;
- run relevant tests/build.

If a check was not run, list it under **Not checked**. Do not call static code review “verified in browser.”

## 10. Fresh-context self-check

Before handoff, answer:

1. Cover the logo: could this belong to an unrelated product?
2. Neighbor test: would a competitor get the same screen from the same prompt?
3. Did the number of cards, borders, and tinted backgrounds decrease where appropriate?
4. Does every color carry meaning?
5. Does every dot/badge/pill show a real state?
6. Is the top task's control still findable and reachable?
7. Did the detector and wiring check pass?
8. What remains unverified?

If the host supports a fresh subagent/session, give it only after-screenshots and the one-line product description. Otherwise perform the checklist in a separate review pass. Do not require subagents for portable execution.
