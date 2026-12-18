# SCSS / CSS style (Angular component and global styles)

Load when editing `*.scss` / `*.css`. Baseline: [angular-baseline.md](angular-baseline.md).
For Tailwind projects, follow `angular-developer` → `references/tailwind-css.md`
instead of the class-naming rules here. For Ionic, prefer Ionic CSS variables and
utilities (`ionic-app-development`).

## Rules

- **Component styles are encapsulated.** Keep them in the component's
  stylesheet and style the host with `:host`. Don't use `::ng-deep` (deprecated
  in practice). Expose theming through CSS custom properties instead.
- **Design tokens** (color, spacing, radius, typography, z-index, motion) are CSS
  custom properties defined once (`:root` or a theme class) and consumed
  everywhere. No hard-coded hex values or magic pixel numbers in components.
- **Use SCSS features sparingly:** `@use` (never `@import`), small mixins for
  breakpoints or focus rings, and nesting at most 3 levels. Prefer native CSS
  (custom properties, `:is()`, `:where()`, container queries, logical
  properties, CSS nesting) where it is supported.
- **Layout:** Flexbox and Grid. Use logical properties (`margin-inline`,
  `padding-block`) for RTL readiness. Use `gap` instead of margins between children.
- **Units:** `rem` for type and spacing, `%`/`fr`/`min()`/`clamp()` for fluid
  sizing, `px` only for hairlines.
- **Responsive:** mobile-first `min-width` media queries or container queries
  with shared breakpoint tokens.
- **Accessibility in CSS:**
  - Visible focus: `:focus-visible { outline: 2px solid var(--focus-ring); outline-offset: 2px; }`.
    Never use `outline: none` without a replacement.
  - Respect `prefers-reduced-motion` and `prefers-color-scheme`.
  - Text contrast of at least 4.5:1 (3:1 for large text and UI components).
  - Don't convey state by color alone.
  - Hide visually but keep for screen readers with a shared `.visually-hidden`
    utility.
- **Performance:** animate only `transform` and `opacity`. Reserve space for
  media and deferred content (`aspect-ratio`, explicit sizes) to avoid CLS. Avoid
  large global stylesheets, and keep `styles.scss` to tokens, resets and utilities.
- **Selectors:** low specificity, class-based. No IDs and no `!important`
  (except utility overrides by convention). Use BEM-style or the project's
  convention for global classes.
