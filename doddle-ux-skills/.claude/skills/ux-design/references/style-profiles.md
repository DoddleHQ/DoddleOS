# Optional Style Profiles

Style profiles are treatment constraints, not substitutes for product research. The product's brand color, typeface, content, and users always win. Do not apply a style profile during a diagnosis-only review unless the user asks for a restyle.

## Material You / Android-native

Use when the product is an Android app, cross-platform mobile app with Material conventions, or the user asks for Material 3.

- Use Material color roles and dynamic-color-safe tokens.
- Prefer `NavigationBar` for 3–5 top destinations; navigation drawer for broader sections.
- Use Material cards, chips, dialogs, bottom sheets, switches, sliders, and text fields.
- Touch targets around 48 dp with adequate spacing.
- Use platform type scale and state layers for hover/press/focus.
- Avoid web-style hero sections, breadcrumbs, and centered desktop modals.
- Keep brand identity through color, content, and one signature component.

Do not copy a generic purple Material seed theme unless the brand uses it.

## iOS Native / HIG-aligned

Use for iPhone/iPad apps or when the user asks for an Apple-native feel.

- Prefer tab bar for primary destinations, navigation stack for drill-in, sheets for short tasks.
- Respect safe areas, Dynamic Island/notch, home indicator, and keyboard avoidance.
- Use system typography or the brand font with Dynamic Type scaling.
- Use 44 pt minimum targets and expanded hit areas for small controls.
- Use native buttons, lists, toggles, pickers, alerts, and sheets where possible.
- Support swipe-back/predictive back and standard navigation gestures.
- Use semantic colors for light/dark mode rather than inverted hex values.
- Avoid custom tab bars/back buttons that break platform behavior.

## Monochrome / Tool-grade

Use for developer tools, admin dashboards, finance/operations products, or dense workflows.

- Neutral palette with one restrained accent reserved for primary/active/destructive states.
- High information density, compact spacing scale, strong table/list alignment.
- Use borders and subtle backgrounds rather than heavy shadows.
- Typography and tabular numbers carry hierarchy.
- Avoid decorative gradients, large marketing heroes, emoji icons, and empty illustration.
- Ensure focus rings and keyboard shortcuts are visible.
- Keep destructive actions separated and reversible where possible.

Risk: monochrome can become generic. Add product-specific data density, terminology, and one signature workflow detail.

## Editorial / Content-led

Use for reading, food, culture, lifestyle, bakery, restaurant, or content-heavy websites.

- Typography, imagery, and whitespace create identity.
- Use a clear reading measure and strong heading scale.
- Navigation is quiet; content and primary action are prominent.
- Use editorial spacing and section rhythm rather than many cards.
- Color may be warm/brand-led but must preserve contrast.
- Images should be real product/food/place imagery, not generic stock.
- Avoid app-like tab bars and dense dashboard components on marketing pages.

Risk: editorial whitespace can hide the task. Keep reservations, ordering, contact, or signup actions reachable.

## Applying a profile

Before restyling:

1. Read `.ux-design/chart.md` brand constraints.
2. Record the selected profile and why.
3. Preserve brand color/type unless the user explicitly asks to replace them.
4. Map profile tokens to the project's existing tokens/components.
5. Fix task/state/accessibility issues before visual polish.
6. Verify light/dark, text scaling, touch targets, and keyboard behavior.
7. Run the cover-the-logo and neighbor tests after treatment.

A style should make the product feel more like itself, not like the profile's demo.
