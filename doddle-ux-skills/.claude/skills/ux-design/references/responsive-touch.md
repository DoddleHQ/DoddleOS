# Responsive, Mobile and Touch UX

Use this reference for viewport, reflow, touch, safe-area, mobile-input, and cross-device issues.

## Viewport tiers

Test the tiers relevant to the product rather than only the latest phone:

- small mobile: ~320–390 px;
- large mobile: ~390–430 px;
- tablet: ~768–834 px;
- laptop: ~1024–1440 px;
- desktop/wide: ~1440–1920 px.

Use actual user analytics when available. Do not invent the most common device.

## Layout checks

- No horizontal scrolling on standard pages at mobile widths.
- Content reflows; tables and complex data have horizontal containment or alternative layouts.
- Text remains readable without manual zoom.
- Primary content appears before secondary decoration.
- Fixed headers, bottom bars, and sticky CTAs do not cover content.
- Use dynamic viewport units where mobile browser chrome makes `100vh` unreliable.
- Landscape orientation remains usable.
- Grid columns reduce predictably; cards do not overflow.
- Long words, URLs, IDs, and user content wrap safely.
- Images and media scale within their containers.

## Touch and pointer

- Primary tap targets have adequate size and spacing; common guidance is 44×44 pt/px or 48×48 dp.
- Expand the hit area around small icons without changing visual size.
- Do not place essential actions only on hover.
- Press feedback appears quickly and does not shift layout.
- Avoid nested tap/drag/scroll gestures that conflict.
- Swipe gestures have visible affordance and an accessible alternative for critical actions.
- Thumb zones matter for frequent mobile actions; place primary actions within easy reach.
- Destructive actions should not be placed where they are easily triggered accidentally.

## Mobile forms

- Use appropriate keyboard types: email, telephone, number, URL.
- Use autocomplete and autofill attributes.
- Keep forms short; use progressive disclosure for optional fields.
- Avoid hover-only helper text.
- Ensure error messages remain visible after keyboard appears.
- Date and select controls should use platform-native patterns unless a custom picker is tested.
- Do not rely on double-tap or pinch for essential actions.

## Navigation

- Mobile navigation prioritizes top tasks, not every desktop item.
- Bottom navigation is for top-level destinations; avoid overloading it.
- Hamburger menus need clear labels and accessible state.
- Back behavior should respect multi-step flows and unsaved data.
- Deep links should restore the correct screen and state.
- Sticky CTAs should not cover form errors, legal text, or final confirmation.

## Safe areas and native shells

For iOS/Android/RN/Flutter/Electron/Tauri:

- Respect status bars, notches, home indicators, and system gestures.
- Add safe-area padding to fixed headers, tab bars, and bottom CTAs.
- Avoid custom bars that duplicate system navigation unless the platform pattern requires it.
- Test keyboard avoidance.
- Check permissions, camera, file picker, and share-sheet flows on device.

## Responsive typography and spacing

- Use a modular type scale rather than arbitrary font sizes.
- Body text should generally be at least 16 px on mobile web to reduce automatic zoom and improve readability.
- Line length should stay comfortable: roughly 35–60 characters on mobile and 60–75 on desktop for long-form text.
- Use spacing tokens or a consistent 4/8 px rhythm.
- Headings should balance/wrap naturally; avoid awkward orphan words where CSS supports it.

## Performance perception

UX review can flag perceived-performance issues without replacing technical SEO/performance audits:

- blank screens during loading;
- layout shift when images/ads/fonts load;
- spinners that flash for fast actions;
- long blocking operations without progress;
- autoplay video or heavy animation on mobile;
- delayed tap feedback;
- content hidden until scroll animations run.

Route Core Web Vitals and bundle/performance diagnostics to `seo-technical` or frontend performance tooling.

## Cross-platform translation

| Concept | Web | iOS | Android / Material |
|---|---|---|---|
| Primary navigation | Header/nav/sidebar | Tab bar/navigation stack | Bottom nav/navigation drawer |
| Transient surface | Dialog/popover/toast | Sheet/alert | Dialog/bottom sheet/snackbar |
| Selection | Select/combobox/radio | Picker/menu | Dropdown/date picker/chips |
| Back | Browser/back link | Navigation bar back/swipe | System back/predictive back |
| Touch target | CSS min size | 44 pt guidance | 48 dp guidance |

Do not force one platform's idiom onto another without a product reason.
