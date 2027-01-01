# Wireframes, Interaction Specs and Handoff

Use this reference when the user needs a new flow, screen structure, wireframe, state table, or developer-ready UX specification.

## Before drawing

Confirm:

- primary user task;
- entry point and success criterion;
- platform and viewport;
- required data and constraints;
- existing components/design system;
- whether the output is a low-fidelity wireframe or a detailed spec.

Do not invent business rules, prices, patient data, or permissions. Mark unknown rules as assumptions.

## Flow first, screen second

For every screen, define:

1. route or entry point;
2. user goal;
3. primary action;
4. required content/data;
5. possible states;
6. exit/next step;
7. error/recovery path.

## Text wireframe conventions

Use simple blocks:

```text
┌──────────────────────────────┐
│ Logo        Nav   [Action]   │
├──────────────────────────────┤
│ Page title                  │
│ One-line value/instructions  │
│                              │
│ [Primary action] [Secondary] │
│                              │
│ Supporting content / form    │
└──────────────────────────────┘
```

Keep wireframes low-fidelity unless visual design is requested. Focus on hierarchy and behavior.

## Mermaid flow example

```mermaid
flowchart TD
  A[Entry screen] --> B[Input required data]
  B --> C{Validation}
  C -- Invalid --> B
  C -- Valid --> D[Processing]
  D --> E{Result}
  E -- Success --> F[Confirmation + next action]
  E -- Failure --> G[Error + retry/edit]
```

## Screen state table

| State | Trigger | Content | Action |
|---|---|---|---|
| Default | Screen opens | Form/empty content | Primary CTA |
| Loading | Submit/query starts | Progress/skeleton | Disable duplicate submit |
| Empty | No records | Explanation + create/import | One primary action |
| Error | Validation/network failure | Cause + fix | Edit/retry |
| Success | Action completed | Confirmation + result | Next step/undo |
| Disabled | Permission/rule blocks action | Explain why | Contact/admin/learn more |

## Component interaction spec

For each important component, specify:

- purpose;
- variants;
- default/hover/focus/pressed/disabled/loading/error states;
- keyboard behavior;
- accessibility name/role/state;
- responsive behavior;
- content rules and truncation;
- analytics event if relevant;
- edge cases.

Example:

```text
Component: Booking time picker
- Default: available slots as selectable list.
- Loading: skeleton rows; no layout jump.
- Empty: “No times available on this date” + choose another date.
- Error: inline error + retry.
- Keyboard: arrow keys move between dates/slots; Enter selects.
- A11y: radiogroup for slots; selected slot has aria-checked.
- Mobile: full-width touch rows; sticky confirm button after selection.
```

## Handoff acceptance criteria

Write testable criteria:

- User can complete the primary task at 375 px and 1440 px.
- All controls are keyboard reachable with visible focus.
- Form errors appear near fields and in an error summary.
- Loading, empty, error, success, and disabled states are designed.
- Primary CTA remains visible without covering content.
- Text meets contrast requirements when measured.
- No horizontal scroll at supported mobile widths.
- Focus returns to the trigger after modal close.
- Analytics events fire for primary and error states.

## Relationship to page-build-spec

Use this skill for UX structure, flows, states, and interaction behavior. Use `page-build-spec` when approved marketing copy must be converted into a section-by-section developer build spec with content slots and event bindings.

## Prototype guidance

- Low fidelity: text/ASCII/Mermaid is enough to test structure.
- Clickable prototype: link screens and include realistic content.
- Do not use lorem ipsum for usability testing if real labels/data are available.
- Test the prototype on the target device when mobile behavior matters.

## Deliverable checklist

- [ ] User flow with happy and error paths
- [ ] Wireframes for key screens
- [ ] State table
- [ ] Component/interaction notes
- [ ] Responsive rules
- [ ] Accessibility notes
- [ ] Analytics/error events
- [ ] Acceptance criteria
- [ ] Open assumptions and missing business rules
