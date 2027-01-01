# Visual Craft, Hierarchy and Design Tokens

Use this reference when the structure is sound but the interface looks inconsistent, generic, crowded, or unpolished. Visual craft supports usability; it is not a substitute for it.

## Visual hierarchy

- One primary action per view or section.
- Headings, body, labels, captions, and disabled text form a consistent scale.
- Size, weight, spacing, color, and position should agree on importance.
- Avoid competing bright colors and multiple primary buttons.
- Group related elements with spacing before adding borders or cards.
- Use alignment to create invisible columns and reduce scanning effort.

## Spacing and layout

- Use a consistent spacing scale, commonly based on 4 or 8 units.
- Section spacing should be larger than component spacing.
- Avoid arbitrary one-off margins.
- Dense dashboards need tighter spacing than marketing pages, but not cramped controls.
- Use max content widths for long text and wide forms.
- Ensure cards, tables, and forms align to a shared grid.

## Typography

- Limit font families; use one sans family plus optional display/mono family.
- Define heading, body, label, button, caption, and data styles.
- Use tabular figures for prices, timers, tables, and metrics where alignment matters.
- Avoid very small body text, low-contrast gray text, and overly tight line height.
- Sentence case is usually clearer for UI labels; follow brand/platform conventions.
- Do not use all caps for long labels or essential form text.

## Color

Use semantic roles rather than raw hex in components:

- `surface`, `surface-muted`, `border`, `text-primary`, `text-secondary`;
- `primary`, `on-primary`;
- `success`, `warning`, `danger`, `info`;
- focus ring and selected state.

Rules:

- Check contrast for text and meaningful UI boundaries.
- Do not use color alone to communicate status.
- Dark mode should use adapted surfaces and text colors, not simple inversion.
- Keep one accent color for primary actions unless the system defines semantic colors.
- Avoid glow, gradients, and decorative blur when neutral styling solves the hierarchy.

## Elevation, borders and shape

- Use a small set of shadow/elevation levels.
- Prefer borders or subtle backgrounds for separation in dense interfaces.
- Keep border radius consistent by component level.
- Modals, popovers, dropdowns, and cards should have a clear elevation relationship.
- Do not mix many shadow directions, blur amounts, or radius values randomly.

## Icons and imagery

- Use one icon family or a consistent stroke/fill style.
- Icon size, stroke weight, and alignment should follow tokens.
- Do not use emoji as structural icons in professional product UI.
- Icons without visible text need accessible names.
- Images should have purpose, correct aspect ratio, compression, and alt text.
- Logos and brand marks should use official assets and clear space.

## Motion

- Motion should explain state change, hierarchy, or feedback.
- Use transform/opacity for animation where possible.
- Keep durations short and consistent by motion token.
- Respect `prefers-reduced-motion`.
- Do not block input during animation.
- Avoid parallax or large movement that causes disorientation.

## Design tokens

A minimal token structure:

```text
color.primary
color.on-primary
color.surface
color.surface-muted
color.border
color.text-primary
color.text-secondary
color.danger
color.success
color.warning

font.family.ui
font.size.body
font.size.heading
line-height.body

space.1 ... space.8
radius.sm/md/lg
shadow.1/2/3
motion.duration.fast/base/slow
```

### Token review

Check:

- tokens are semantic, not component-specific colors like `blue-500`;
- light and dark themes map to the same roles;
- components do not hardcode hex values;
- spacing/radius/shadow values come from the scale;
- token names match implementation and design files;
- deprecated tokens are documented.

## Design-system drift

Look for:

- duplicate button styles;
- multiple input heights/radii/border colors;
- inconsistent empty states;
- one-off modals;
- icons from different families;
- arbitrary font sizes;
- mismatched spacing between similar pages;
- components that ignore focus/disabled/loading states.

Recommend consolidating the repeated pattern into a component or token rather than fixing every screen independently.

## “Looks generic” diagnosis

Before adding decoration, check whether the design lacks:

1. a clear product point of view;
2. recognizable content and real data;
3. a strong type hierarchy;
4. consistent spacing and alignment;
5. one signature interaction or layout pattern;
6. appropriate density for the task.

Do not solve generic UI with random gradients, glassmorphism, or decorative 3D. Use the product's users, content, and task to choose the style.
