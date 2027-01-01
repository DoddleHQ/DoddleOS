# Heuristic UX Review

Use this lens for an existing screen or flow. Review in task order, not visual order.

## 1. Task purpose

Answer in one sentence:

> What is the user trying to complete on this surface, and how does the interface support that?

Flag when:

- the screen has multiple competing primary actions;
- the page title/heading does not match the user's goal;
- the entry point promised something the screen does not deliver;
- the user cannot tell what to do first.

## 2. Visibility of system status

Check that the interface tells users what is happening:

- loading and progress for slow actions;
- selected, active, expanded, pressed, focus, disabled, and error states;
- confirmation after successful actions;
- background/save/sync status where relevant;
- no silent failure.

## 3. User control and recovery

- Back/cancel/close behaves predictably.
- Destructive actions require confirmation or undo.
- Users can edit entered data after errors.
- Modals can be dismissed and focus returns to the trigger.
- Unsaved changes are guarded only when changes exist.
- Dangerous actions are visually separated from safe actions.

## 4. Consistency and standards

- Similar actions use similar labels, icons, placement, and interaction.
- Components behave consistently across pages.
- Platform conventions are respected on mobile/desktop.
- Terminology matches the user's vocabulary, not internal system names.

## 5. Error prevention

- Constraints, helper text, defaults, and confirmation prevent mistakes.
- Irreversible choices explain consequences before submission.
- Forms preserve input after errors.
- Disabled controls explain why when the reason is not obvious.

## 6. Recognition rather than recall

- Required actions and options are visible or easily discoverable.
- Labels are clear without remembering prior screens.
- Recent/contextual information is shown where needed.
- Icons have text labels or accessible names when meaning is not universal.

## 7. Flexibility and efficiency

- New users get a clear path; expert users get shortcuts, defaults, recent items, or bulk actions.
- Repetitive work can be accelerated without complicating the default path.
- Keyboard shortcuts do not replace visible controls unless appropriate.

## 8. Aesthetic and minimal design

- Every element supports the task, trust, or necessary context.
- Visual hierarchy shows what matters first.
- Density matches the task: spacious for marketing/onboarding, compact for dashboards.
- Decoration does not hide status, actions, or content.

## 9. Error recovery

Error messages must include:

1. what happened;
2. why, in user terms;
3. how to fix it;
4. a visible action when possible.

Avoid “Invalid input” with no field-level explanation.

## 10. Help and documentation

- Help is contextual and close to the task.
- Empty states explain next steps.
- Complex tools provide examples, defaults, or guided setup.
- Documentation is findable from the relevant screen.

## Review sequence

1. Complete the primary task as a new user.
2. Repeat the most common secondary task.
3. Trigger invalid input, network failure, empty data, and permission denial.
4. Resize and reflow.
5. Use keyboard only.
6. Inspect labels, semantics, and focus.
7. Review visual hierarchy and consistency.
8. Compare against platform/surface playbooks.

## Finding prompt template

```text
On <surface>, <observed condition>.
A user trying to <task> may <impact>.
This violates <principle>.
Change <specific design/code/content fix>.
Verify by <test/observation>.
```
