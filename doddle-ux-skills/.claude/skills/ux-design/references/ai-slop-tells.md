# AI-Slop and Template-Look Tells

Use this reference when a product looks generic, “AI-generated,” like a template, or like one platform was copied onto another. These tells are **review hypotheses**, not automatic defects. A real brand system, user need, or platform convention can justify a tell; record that as a waiver in the project chart.

Prioritize task-blocking friction and false states before visual taste.

## 1. User friction first

These matter more than gradients:

- Frequently used controls moved, removed, buried, or renamed without reason.
- Familiar gestures, back behavior, URLs, or deep links given a new meaning.
- Core tasks hidden several screens deep or interrupted by AI features, promos, ratings, cookie walls, or upsells.
- Destructive or upsell controls placed next to common actions.
- Common actions outside thumb reach on mobile.
- Controls that look interactive but do nothing, respond late, or trigger the wrong item.
- Key actions clipped, overlapped, or unreachable at supported viewports/text sizes.
- Selected, active, read, unread, or error states that are indistinguishable, especially in dark mode.
- Excessive padding, chrome, greetings, or dashboards that push the user's actual task below the fold.

## 2. Truthfulness tells

The interface says something the product cannot prove.

- A failed request rendered as an empty state, such as “No orders yet” when loading failed.
- Totals computed from only the loaded page or current view.
- “Live,” “recent,” or “updated” labels attached to cached/stale data.
- Buttons or links whose destination differs from their label.
- Invented metrics, uptime, user counts, ratings, savings, or social proof.
- Placeholder people, logos, testimonials, addresses, prices, `John Doe`, `Acme Inc`, `$123,456`, or Lorem ipsum left in real flows.
- Trust/privacy claims contradicted by visible trackers, ads, or data sharing.
- Approximate or redrawn brand logos.

A real metric is not a tell. Ask for its source, window, and calculation before flagging it.

## 3. Platform mismatch

### “Website in a phone” — native/mobile app

- Hamburger menu replacing a few top-level destinations that should be tabs.
- Marketing hero, feature grid, footer, or browser-style chrome inside an app.
- Breadcrumbs inside a native task flow.
- Hover-dependent controls.
- Hand-built back buttons or navigation bars that break swipe/predictive back.
- Centered web modals for tasks that belong in sheets or pushed screens.
- Tiny text links as primary actions.
- Long forms without mobile input types, sensible order, or keyboard avoidance.

### “App that breaks the web” — website/web app

- `div` or `span` controls without real button/link semantics or keyboard support.
- Removed focus rings with no replacement.
- Zoom disabled or text clipped at 200% zoom/largest text size.
- Back button that loses state, form data, or the expected URL.
- Hash-only navigation where a real route/shareable URL is expected.
- Native browser behavior replaced by a custom widget with no keyboard/ARIA parity.

## 4. Interaction and state tells

- No pressed/active feedback on tappable controls.
- Happy path only: missing loading, empty, error, offline, success, or permission-denied states.
- Spinner for content whose shape is known; skeleton for every tiny action.
- Keyboard covers the focused input; wrong mobile keyboard; no keyboard submit/dismiss path.
- Content under notch, status bar, home indicator, or system gestures.
- Broken swipe-back or predictive back.
- Long lists rendered all at once where virtualization or lazy loading is needed.
- Every element fades/slides in on mount; animations block input.
- `transition: all`, animating width/height/top/left, cards scaling on hover, or infinite pulse/bounce.
- Count-up metrics that animate from zero on page load.
- Fixed text sizes or fixed-height containers that clip enlarged text.

## 5. Old generated default

The 2023-era AI look:

- Purple/indigo/blue-to-pink gradients on heroes, buttons, backgrounds, or text.
- Template starter theme/color/title left unchanged.
- Tailwind indigo/violet as the default accent without brand justification.
- Gradient text, colored glow shadows, decorative blobs, or glass everywhere.
- Sparkle icons used as generic feature icons.
- Emoji used as structural icons.
- Stock Lucide/Zap/Rocket/Shield icons at default size standing in for product meaning.
- Cards inside cards inside cards.
- Permanent “New,” “Beta,” or “Hot” badges with no lifecycle.
- Generic marketing copy: “Unlock your potential,” “seamless,” “effortless,” “supercharge,” “all in one place.”

## 6. New tasteful default

The replacement can be just as generic. Check whether the after design swapped one template for another.

- Every surface white/off-white, every group a rounded card with 1px gray border and soft shadow.
- One radius, one blue/black accent, and no other meaningful color.
- An icon in a tinted rounded square at the start of every row.
- A thick colored stripe down one side of every card/panel.
- Decorative `01`, `02`, `03` on feature cards that are not ordered steps.
- Colored dots beside labels that carry no actionable status.
- Small gray tracked-caps eyebrows above every section.
- One word in every heading colored, italicized, or highlighted.
- Meta joined with middle dots and arrows glued to every link/button label.
- Large empty margins presented as calm while task content gets less space.
- Gray secondary text repeating the title.
- Three stat tiles at the top of every screen.
- One font size/weight doing every job; Inter as the only font without a brand reason.
- Black 900-weight headings in dense app UI.
- Arbitrary spacing values and one-off corner radii/weights instead of tokens.
- Centered text where a left-aligned list would be faster.
- Low-contrast gray text on tinted backgrounds.
- Duplicate buttons performing the same action.

**Cover-the-logo test:** hide the product name/logo. Could the screen belong equally to a bank, fitness app, and todo app? If yes, it is still generic.

## 7. UI copy tells

- “Welcome back!” consuming the primary space.
- “Oops! Something went wrong” with no cause or next step.
- Subtitle repeats the title in different words.
- Exclamation marks used as personality.
- Vague buttons: “Submit,” “OK,” “Click here.”
- Interface narration: “Click the button below,” “Use the form above,” “This chart shows…”
- Reassurance notes under every button instead of real policy at the decision point.
- One-word-sentence slogans: “Plan. Track. Ship.”
- Em dashes joining short UI phrases where a comma or period is clearer.
- Empty values shown as `?`, `—`, or blank without an accessible explanation.

Fix copy in its source file/CMS/translation key, not by hard-coding a rendered component. List every changed string in the report.

## 8. Common detector IDs

When using the optional external detector, common IDs include:

`slop-gradient`, `gradient-text`, `template-theme`, `default-accent`, `default-font`, `glow-shadow`, `status-dot`, `nested-cards`, `glass-everywhere`, `sparkle-icon`, `default-lucide`, `emoji-icon`, `unvirtualized-list`, `fixed-text-size`, `back-gesture`, `drawer-nav`, `breadcrumbs-in-app`, `hover-only`, `keyboard-cover`, `safe-area-off`, `tracked-caps-label`, `icon-tile`, `decorative-blob`, `transition-all`, `hover-scale`, `decorative-pulse`, `reduced-motion`, `entrance-everywhere`, `unverified-claim`, `clickable-div`, `focus-removed`, `img-no-alt`, `placeholder-label`, `zoom-disabled`, `oops-error`, `buzzword-copy`, `welcome-back`, `vague-button`, `invented-stat`, `hover-no-focus`, `accent-word`, `template-punctuation`, `placeholder-content`, `edge-stripe`, `narrated-ui`, `reassurance-note`, `staccato-slogan`, `static-badge`, `decorative-numbering`, `heavy-weight`, `off-grid-spacing`, `token-sprawl`, `count-up`, `em-dash`, `rtl-physical`.

A detector hit is a **lead**, not a final finding. Open the code and running screen, check whether the brand or platform justifies it, then report the verified issue.

## 9. Review order

1. Can users complete the top task?
2. Are labels, numbers, states, and claims true?
3. Does it respect the platform and input method?
4. Are loading/empty/error/keyboard/focus states present?
5. Does layout/type/color support the task?
6. Does it look like this product rather than a template?
7. Only then critique style and polish.
