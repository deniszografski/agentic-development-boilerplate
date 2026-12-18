---
paths:
  - "**/*.scss"
  - "**/*.css"
---
<!-- Generated from rules/web/styles.md by scripts/sync.py - edit the source, not this file. -->

Read `style-guide/scss.md`. Use design tokens (CSS custom properties), keep
component styles encapsulated (no `::ng-deep`), keep `:focus-visible` rings,
respect `prefers-reduced-motion`, and animate only `transform` / `opacity`.

- For Tailwind projects, follow `angular-developer` → `references/tailwind-css.md`.
- For Ionic, use theming via Ionic CSS variables (`ionic-app-development`).
- For visual design quality, use `frontend-design`.
