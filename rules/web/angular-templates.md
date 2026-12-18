---
description: Angular component templates - load the template and accessibility style guides.
globs:
  - "**/*.html"
alwaysApply: false
---

For Angular templates, read `style-guide/html-templates.md` and
`style-guide/accessibility.md`:

- Native control flow (`@if`, `@for` with `track`, `@switch`, `@defer`). No
  `ngClass` / `ngStyle`. No heavy expressions.
- Every interactive change must pass AXE and meet WCAG 2.2 AA. Use the
  `web-accessibility` skill for audits.
- In Ionic projects, use Ionic components per `ionic-angular` /
  `ionic-app-development`.

For plain HTML outside Angular, apply `web-accessibility` and `frontend-design`.
