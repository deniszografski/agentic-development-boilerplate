# Accessibility (Angular UI)

Load for any interactive or visual UI change. The bar: **every change passes
AXE checks and meets WCAG 2.2 AA.** Full audit guidance: `web-accessibility`
skill. Angular-specific APIs: `angular-developer` → `references/angular-aria.md`.

## Semantics first

- Use native elements: `<button>` for actions, `<a href>` / `routerLink` for
  navigation, `<label for>` + `<input>`, `<fieldset>` / `<legend>`, `<table>`
  for tabular data, landmarks (`<header>`, `<nav>`, `<main>`, `<footer>`), and a
  logical heading order (one `h1` per page).
- **ARIA only when native semantics can't express it.** The first rule of ARIA:
  don't use it if HTML can do it. Never put `role="button"` on a `div` when a
  `<button>` works.
- For complex widgets (combobox, listbox, menu, tabs, tree, grid), use Angular
  Aria or CDK a11y primitives rather than hand-rolling keyboard and ARIA behavior.

## Keyboard and focus

- Everything operable by mouse is operable by keyboard (Tab, Shift+Tab, Enter,
  Space, Escape, arrow keys per the ARIA Authoring Practices pattern).
- Visible focus indicator on every focusable element (see [scss.md](scss.md)).
- **Focus management:**
  - Route change: move focus to the main heading or `<main>` and update the
    document title (`TitleStrategy` or route `title`).
  - Dialogs: trap focus inside, return focus to the trigger on close, close on
    Escape (CDK Dialog does this).
  - After deleting or adding items, move focus to a sensible neighbor.
- No positive `tabindex`. Use `tabindex="-1"` only for programmatic focus targets.

## Names, states, announcements

- Every control has an accessible name: a visible label, `aria-label` for
  icon-only buttons, or `aria-labelledby`.
- Images: meaningful `alt`. Decorative images get `alt=""`.
- Reflect state with native attributes or ARIA (`disabled`, `aria-expanded`,
  `aria-selected`, `aria-current="page"`, `aria-invalid`).
- Errors: associate them with fields via `aria-describedby`, announce them, and
  don't rely on color alone.
- Announce async results (saved, loaded, errors) with `LiveAnnouncer` or an
  `aria-live="polite"` region.

## Visual

- Contrast of at least 4.5:1 for text and at least 3:1 for large text, icons and
  focus rings.
- Content reflows at 320 CSS px and up to 200% zoom without loss.
- Touch targets of at least 24×24 CSS px (WCAG 2.2 AA). 44×44 is recommended on
  mobile and Ionic.
- Respect `prefers-reduced-motion`.

## Verify

- Run AXE (browser extension, `@axe-core/playwright` in e2e, or Lighthouse) on
  changed screens.
- Do a keyboard-only pass through the changed flow.
- Do a screen-reader spot check (VoiceOver / NVDA / TalkBack) for new widgets.
- In component tests, query by role and label (`getByRole('button', { name: 'Save' })`).
