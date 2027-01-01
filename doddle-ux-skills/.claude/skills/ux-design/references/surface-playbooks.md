# Surface Playbooks

Use the general UX references first, then apply the priorities for the surface.

## Marketing websites and landing pages

Primary user question: “Is this for me, what do I do next, and can I trust it?”

Focus on:

- above-the-fold value proposition and primary CTA;
- message match from ad/search/referral;
- scannable hierarchy and proof placement;
- navigation that supports research without distracting from conversion;
- short forms and clear privacy/trust cues;
- mobile click-to-call and sticky CTA where appropriate;
- fast perceived load and no layout shift;
- footer NAP/contact/legal clarity for local businesses;
- content readability and accessible contrast.

Route persuasion/copy/CTA experiments to `page-cro`. UX review should focus on clarity, structure, interaction, accessibility, and task completion.

Common failures:

- hero is clever but does not explain the offer;
- too many competing CTAs;
- form asks for unnecessary fields;
- trust proof is buried;
- mobile CTA is below long content;
- decorative images add no information;
- cookie/chat overlays block the primary action.

## SaaS and product UI

Primary user question: “Can I complete my work quickly and understand the system state?”

Focus on:

- app shell, navigation, and wayfinding;
- dashboard density and data hierarchy;
- list/table/filter/search workflows;
- create/edit forms and validation;
- empty states, onboarding checklists, and sample data;
- permissions, roles, and disabled states;
- notifications, activity, and feedback;
- keyboard shortcuts and bulk actions for expert users;
- destructive actions, undo, and auditability;
- design-token and component consistency.

Route activation/onboarding strategy to `onboarding-cro`; use this skill for interaction and interface quality.

Common failures:

- dashboard shows charts but no next action;
- tables lack sorting, filtering, empty states, or bulk actions;
- forms reset after errors;
- modals stack without focus management;
- advanced features are hidden behind icon-only buttons;
- users cannot tell whether changes saved;
- dense pages use low-contrast gray text.

## Ecommerce

Primary user question: “Can I find the right product, trust it, and check out without friction?”

### PLP/category/search

- filters and facets reflect real product attributes;
- result count, sorting, and active filters are visible;
- no-results state suggests corrections or categories;
- product cards show image, name, price, rating, and key variant;
- pagination/infinite scroll preserves position and back behavior;
- mobile filters are accessible and do not trap focus.

### PDP

- product images, variants, price, availability, shipping, returns, and trust are clear;
- variant selection updates state and errors;
- quantity/add-to-cart feedback is immediate;
- descriptions and reviews support decisions without hiding the CTA;
- stock/backorder messages are honest.

### Cart/checkout

- cart contents, totals, fees, and discounts are visible before payment;
- guest checkout and account creation options are clear;
- address, shipping, payment, and review steps are understandable;
- validation errors preserve data and explain fixes;
- order confirmation includes next steps and support;
- payment errors do not lose the cart.

Use the ecommerce skills for conversion strategy and this skill for interaction/accessibility/state details.

## Mobile apps and cross-platform apps

Primary user question: “Can I do this one-handed, quickly, despite interruptions and device constraints?”

Focus on:

- bottom/tab navigation and top-level destinations;
- safe areas and keyboard avoidance;
- touch targets and gesture conflicts;
- platform conventions for back, sheets, pickers, and permissions;
- loading and offline/network states;
- push/permission context;
- deep links and restoration;
- native controls where custom controls are not necessary;
- text scaling and dynamic type;
- haptic/visual feedback for key actions.

For Flutter/React Native/Electron/Tauri, translate platform terms to the implementation framework but preserve the UX principle.

Common failures:

- hover-only interactions;
- custom tab bars that ignore safe areas;
- tiny close/back buttons;
- forms covered by the keyboard;
- no offline/error state;
- gestures without visible affordance;
- back navigation exits a multi-step task and loses input.

## Desktop and internal tools

Primary user question: “Can I perform repeated, high-volume work efficiently?”

Focus on:

- keyboard operation and shortcuts;
- dense but readable tables/forms;
- persistent navigation and breadcrumbs;
- multi-window/panel behavior;
- saved filters/views;
- bulk actions and undo;
- clear status and audit trails;
- no reliance on touch or hover alone.

## Local-service and booking flows

Primary user question: “Can I call, book, or request a quote with minimal friction?”

Focus on:

- tap-to-call and booking CTA above the fold on mobile;
- short quote forms;
- service-area and availability clarity;
- date/time pickers;
- confirmation and follow-up expectations;
- error recovery for failed booking/payment;
- location-specific NAP and map context.

Route call tracking, speed-to-lead, and follow-up automation to `local-booking`.
