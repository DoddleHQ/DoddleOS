# Accessibility Review

This is a UX-oriented accessibility review, not a legal compliance certificate. Use current WCAG, WAI-ARIA Authoring Practices, and platform accessibility guidance for exact criteria.

## Evidence boundary

- Automated tools catch a subset: missing alt text, some labels, contrast, duplicate IDs, and ARIA misuse.
- They do not prove keyboard usability, screen-reader clarity, logical order, or understandable workflows.
- Mark automated results as `deterministic` only when run in-session; otherwise `user-supplied`.
- Manual keyboard and assistive-technology checks performed here are `observed`.

## 1. Perceivable

### Text alternatives

- Meaningful images have concise `alt` text describing purpose, not filename.
- Decorative images are hidden from assistive technology.
- Icon-only buttons and links have accessible names.
- Complex images, charts, and diagrams have adjacent text or structured alternatives.

### Color and contrast

- Body text should meet at least 4.5:1 against its background; large text and meaningful UI boundaries commonly target 3:1 under WCAG 2.1 AA.
- Do not rely on color alone for error, success, required fields, charts, or selected state.
- Check light and dark mode separately.
- If contrast cannot be measured from a screenshot, mark it unverified.

### Resize and reflow

- Text can enlarge without loss of content or functionality.
- Content reflows at narrow widths without horizontal scrolling for standard text pages.
- Do not disable zoom with `maximum-scale=1` or `user-scalable=no`.

### Media

- Video/audio has captions, transcripts, or alternatives where required.
- Auto-playing media can be paused/stopped.
- Motion respects reduced-motion preferences.

## 2. Operable

### Keyboard access

- Every interactive action is reachable and operable by keyboard.
- No keyboard trap.
- Focus order follows visual and task order.
- Focus indicator is visible and not removed without a replacement.
- Custom widgets support expected keys: Enter/Space, arrows, Escape, Tab.

### Touch and pointer

- Touch targets are large enough and have adequate spacing; common platform guidance is around 44×44 pt/px or 48×48 dp, but verify current platform/WCAG requirements.
- Essential actions are not available only on hover.
- Gestures have button/keyboard alternatives.
- Drag-and-drop has an accessible alternative where the task is important.

### Navigation

- Multiple ways to find pages where appropriate: nav, search, sitemap, breadcrumbs.
- Skip link for repeated navigation on web.
- Page title and headings describe the current view.
- Focus is managed during view changes, modals, and multi-step flows.

### Time limits

- Avoid unavoidable timeouts.
- Warn users before session expiry and allow extension when possible.

## 3. Understandable

### Language

- Page language is declared.
- Mixed-language content uses appropriate language attributes where needed.
- Labels and instructions are clear.

### Predictable behavior

- Focus does not trigger unexpected navigation.
- Form controls and links behave consistently.
- Changes of context are initiated by the user or clearly announced.

### Error identification and recovery

- Errors identify the field and describe how to fix it.
- Error summary links to fields.
- Required fields and formatting requirements are visible.
- Error messages are announced to screen readers.

## 4. Robust

- Use native semantic elements first: `button`, `a`, `input`, `select`, `nav`, `main`, `header`, `footer`, `table`.
- Use ARIA only when native semantics are insufficient.
- ARIA roles, states, and properties match the actual interaction.
- IDs are unique.
- Custom components expose name, role, value, state, and keyboard behavior.

## Component checks

| Component | Check |
|---|---|
| Modal/dialog | Role, labelled title, focus move, focus trap, Escape, return focus |
| Tabs | Correct tablist/tab/tabpanel semantics, arrow-key behavior, selected state |
| Accordion | Button expanded state, region association, keyboard operation |
| Menu | Do not use menu role for ordinary navigation; use native links where possible |
| Combobox/select | Label, expanded state, options, keyboard selection, active descendant |
| Toast/alert | Polite/assertive live region, no focus steal for non-critical messages |
| Form | Label, required state, error association, autocomplete, input type |
| Data table | Caption/headers, scope, readable structure |
| Chart | Text summary/table, not color-only encoding |

## Manual test pass

1. Unplug the mouse and complete the primary task with Tab, Shift+Tab, Enter, Space, arrows, and Escape.
2. Verify focus is visible at every step.
3. Resize to 320/375/768/1024/1440 and check reflow.
4. Run a screen reader pass on the critical path if available.
5. Test zoom to 200% and text spacing.
6. Test reduced motion.
7. Test dark mode and high-contrast/forced-colors where relevant.
8. Run an automated checker and manually verify every issue before reporting.

## Reporting format

For each issue include:

- affected component/page;
- WCAG-oriented principle or criterion if known;
- observed behavior;
- user impact;
- code/selector/screenshot evidence;
- fix;
- manual verification steps.

Avoid claiming legal compliance from a checklist.
