# Design QA and Implementation Review

Use this reference after UI implementation, before release, or when reviewing a frontend PR. The goal is to verify the implemented experience against the intended UX, not to redesign without evidence.

## QA inputs

Prefer:

- running URL or local dev server;
- screenshots/recordings across viewports;
- component/design specs;
- design tokens;
- console/network logs;
- accessibility/performance exports;
- user-flow acceptance criteria.

If only code is available, label runtime behavior as `code-inspection` and request a preview for final sign-off.

## Phase 0 — Setup and baseline

- Open the primary URL/screen.
- Capture baseline screenshot at desktop.
- Note console errors, failed network requests, and missing assets.
- Confirm the route matches the intended screen.

## Phase 1 — Task and interaction flow

Exercise the primary task before inspecting style:

- click/tap primary actions;
- open menus, tabs, accordions, modals, popovers;
- submit valid and invalid forms;
- test back/cancel/close;
- verify loading, empty, error, success, disabled, and confirmation states;
- test destructive actions and undo/confirmation;
- verify unsaved-change guards.

Record blockers with screenshot, selector, or `file:line` when reviewing code.

## Phase 2 — Responsive and viewport QA

Check at least:

- 360/375 px mobile;
- 390/430 px large mobile;
- 768/834 px tablet;
- 1024/1440 px desktop;
- 1920 px wide when relevant.

Look for:

- horizontal overflow;
- clipped/overlapping text or controls;
- sticky bars covering content;
- touch targets too small;
- navigation not collapsing;
- tables/grids overflowing;
- images or media distorting;
- fixed elements colliding with mobile browser chrome.

## Phase 3 — Visual and token QA

Compare implementation with design intent:

- spacing and alignment;
- type scale, weight, line height, truncation;
- color roles and contrast;
- border radius, shadows, borders;
- icon family, size, stroke, alignment;
- button variants and hierarchy;
- dark mode;
- empty/loading/skeleton states;
- responsive image treatment.

Flag design-system drift: one-off colors, arbitrary spacing, duplicate components, inconsistent states.

## Phase 4 — Accessibility QA

- Keyboard-only traversal.
- Visible focus and logical order.
- No keyboard traps.
- Labels and accessible names.
- Modal focus management.
- Form errors and announcements.
- Contrast measurement where values are available.
- Reduced motion.
- Zoom/reflow.
- Screen-reader spot check on the critical path.

## Phase 5 — Edge cases and content stress

Test with:

- very long names, emails, URLs, and words;
- empty data;
- maximum data/large lists;
- special characters and RTL content when supported;
- slow network;
- offline/failed requests;
- expired sessions;
- permissions denied;
- zero results;
- dates/times/time zones;
- currency/number formatting.

Content should wrap, truncate intentionally, scroll within a contained region, or provide expansion—not break layout.

## Phase 6 — Console, network and health

Check:

- console errors/warnings;
- 404 assets;
- failed API calls;
- hydration/render errors;
- layout-shift warnings;
- oversized images or bundles;
- repeated requests or memory leaks in long sessions.

Route performance root-cause work to frontend/performance or `seo-technical`; UX QA reports the user-visible symptom.

## QA report format

```markdown
## Design QA — <screen/URL>
**Verdict:** Ship / Ship after fixes / Needs work
**Viewports:** ...
**Evidence:** screenshots/console/export/code

### Blockers
- Observed → impact → expected → fix → evidence

### High
...

### Medium / Low
...

### Verified working
...

### Retest checklist
...
```

## PR review checklist

- [ ] Primary task works end to end.
- [ ] All new interactive elements have labels and keyboard support.
- [ ] Focus states are visible.
- [ ] Forms preserve input and show recoverable errors.
- [ ] Loading/empty/error/success states exist.
- [ ] Mobile layout has no horizontal overflow.
- [ ] Touch targets and spacing are adequate.
- [ ] Tokens/components are reused.
- [ ] Dark mode and reduced motion are considered.
- [ ] No console errors or missing assets.
- [ ] Edge-case content does not break layout.

Do not approve based on screenshots alone when interaction or accessibility is in scope.
