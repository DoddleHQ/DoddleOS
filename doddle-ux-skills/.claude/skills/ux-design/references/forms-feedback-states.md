# Forms, Feedback and Interaction States

Use this reference for forms, validation, buttons, modals, toasts, loading, empty, error, success, and destructive states.

## Form structure

- Ask only for information required to complete the next step.
- Group related fields with visible labels and logical order.
- Use one column for most forms; multi-column only for short related fields.
- Place labels above fields when space permits.
- Do not use placeholders as the only label.
- Mark required and optional fields consistently.
- Use the correct input type and autocomplete attributes.
- Preserve user input after validation errors.
- Do not block paste, including passwords and one-time codes.
- Explain why sensitive information is needed.

## Field-level guidance

| Field issue | Fix |
|---|---|
| Ambiguous label | Use the user's word and describe the expected value |
| Format uncertainty | Show format example or accept flexible formatting |
| Password rules hidden | Show requirements before submission |
| Phone/email errors | Give specific correction, not “Invalid input” |
| Long dropdown | Use searchable select or combobox when options are many |
| Date selection | Use native date input or a clear picker; avoid impossible free-text formats |
| File upload | State accepted types, size limit, progress, and failure/retry |
| Address | Support lookup where available and allow manual correction |

## Validation timing

- Do not show errors before the user has entered and left a field.
- Validate on blur for format issues; re-validate after the user fixes an error.
- On submit, show an error summary when there are multiple errors.
- Link the summary to each field and move focus appropriately.
- Clear field errors as soon as the value becomes valid.
- Keep the submit button enabled unless a request is in flight; show what must be fixed after submit.

## Error message pattern

```text
What happened: Email address is missing @.
How to fix: Enter a work email such as name@company.com.
```

Avoid:

- “Error”
- “Invalid value”
- “Something went wrong” without a next step
- blaming the user

## Required states

Every interactive surface should define:

| State | User need |
|---|---|
| Default | What the control does |
| Hover | Pointer affordance on devices with hover |
| Focus | Visible keyboard focus |
| Pressed/active | Immediate touch/click feedback |
| Disabled | Why unavailable, when reason is not obvious |
| Loading | Action is processing; prevent duplicate submission |
| Success | Confirmation and next step |
| Error | What failed and how to recover |
| Empty | Why empty and what to do next |
| Read-only | Distinct from disabled and editable fields |

## Loading

- For under ~1 second, avoid flashing spinners.
- For longer operations, show progress, skeleton, or status text.
- Disable duplicate submission only while the request is in flight.
- Use idempotency for payments and critical writes.
- If a request times out, offer retry and preserve data.

## Empty states

A useful empty state contains:

1. what this area is for;
2. why it is empty;
3. one primary action;
4. optional example, template, or import path.

Avoid empty states that only say “No data.”

## Success states

- Confirm the completed action in the user's terms.
- Show the result or next step.
- Provide undo for reversible destructive actions when feasible.
- Do not use a toast as the only record of a critical outcome.

## Destructive actions

- Use clear action labels: “Delete project,” not “OK.”
- Explain consequences and whether deletion is recoverable.
- Require confirmation for irreversible or bulk actions.
- Separate destructive styling from primary actions.
- Provide undo or trash/recycle where technically possible.

## Modals and dialogs

- Open with focus moved into the dialog.
- Keep Tab focus trapped within the modal while open.
- Close on Escape when safe.
- Return focus to the trigger on close.
- Do not close accidentally on backdrop click when unsaved input exists.
- Use `aria-modal`, dialog role, labelled title, and described description where applicable.

## Toasts and announcements

- Toasts should not steal focus.
- Use polite live regions for non-critical updates.
- Use alert semantics for urgent errors.
- Keep critical messages visible until acknowledged or resolved.
- Auto-dismiss only non-critical confirmations.

## Microcopy checklist

- Buttons describe the outcome: “Save changes,” not “Submit.”
- Error copy explains recovery.
- Empty-state CTA matches the user's goal.
- Confirmation copy names the object and consequence.
- Avoid internal status names and engineering jargon.

## Verification

- Complete the form with keyboard only.
- Submit empty, invalid, and boundary values.
- Test paste, autofill, password managers, and mobile keyboards.
- Test slow network and double submit.
- Verify focus order, error summary, and screen-reader announcements.
- Confirm data remains after errors and accidental navigation where expected.
