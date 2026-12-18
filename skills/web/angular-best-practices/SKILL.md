---
name: angular-best-practices
description: Team guardrails for modern Angular (v20+) - version detection, feature architecture, standalone and lazy routes, signals-first state, inject(), native control flow, Signal Forms, SSR safety, performance, WCAG AA, testing; routes to style-guide/. Use when writing, reviewing or planning Angular or Ionic-Angular code, or asked "Angular best practice", "modernize this Angular code".
metadata:
  kind: original
  roles: planner, implementer, verifier
  sources: "Angular official AI rules (angular.dev/assets/context/best-practices.md, MIT) and angular.dev style guide; themes aligned with angular.st Angular Best Practices"
---

# Angular best practices (guardrails)

This skill is the **decision layer** on top of the official `angular-developer`
skill, which holds the API-level references. It encodes the rules a team agrees on,
so agents and humans write the same Angular. Deep, file-type rules live in
`style-guide/` and load only for the files you touch (see the routing table).

Sources: Angular's official AI rules file (<https://angular.dev/assets/context/best-practices.md>)
and style guide (<https://angular.dev/style-guide>). Topic coverage is aligned
with angular.st's *Angular Best Practices* themes
(<https://angular.st/en/expertise/angular-best-practices>): modern APIs, forms,
DI, signals, state, testing, performance, accessibility, PWA and agentic
workflows. Their detailed rule set is not public and is not reproduced here.

## 0. Operating contract (agents)

1. **Detect the version first.** Read `@angular/core` in `package.json`. Rules
   tagged *v20+* / *v22+* below apply only at or above that version. On older
   versions, follow the existing code's patterns and suggest migrations
   separately (`ng update`, the Angular CLI MCP `onpush_zoneless_migration` and
   related tools; see `angular-developer` → `references/migrations.md`, `references/mcp.md`).
2. **Match the project before the book.** Existing conventions (naming suffixes,
   folder layout, test runner, state library, lint rules) win over these
   defaults. Don't mass-modernize unrelated code. Propose it.
3. **Minimal, focused diffs.** Preserve user edits and formatting. Never revert
   changes you didn't make.
4. **Use the CLI for scaffolding** (`ng generate ...`) so files land where the
   workspace config expects, then edit.
5. **Verify:** run `ng build` (and lint and the relevant tests) before declaring
   done. See `testing-mindset`.
6. **Don't start `ng serve`** (or `ionic serve`) unless asked. Don't add
   dependencies without saying why and getting the user's OK.
7. **Don't invent APIs.** If unsure an API exists in this version, check the
   `angular-developer` references or <https://angular.dev>.

## 1. Architecture

- **Standalone everything.** Don't create NgModules for new code. *v20+:* don't
  write `standalone: true`, because it's the default.
- **Domain-first folders** ("screaming architecture"): `core/` (app-wide
  singletons, interceptors, guards), `features/<domain>/` (routes, pages, feature
  state, data access), `shared/` (presentational UI, pipes, utils). Features don't
  import each other's internals. Lift shared code into `shared/` or a domain library.
- **Lazy-load feature routes** (`loadComponent`, `loadChildren` with route arrays).
  Keep `app.routes.ts` thin.
- **Container vs presentational:** route or page components orchestrate data and
  state. Presentational components take `input()`s, emit `output()`s, and inject
  no data services.
- **Services have one responsibility:** data access (API client), state (store),
  or domain logic. Not all three.
- For non-trivial planning, apply `clean-architecture`: components are humble
  views, services act as use cases or gateways, and HTTP stays at the edge.

## 2. Components and templates

- `input()`, `input.required()`, `output()`, `model()` (two-way) instead of
  decorators. `viewChild()` / `contentChild()` signal queries.
- **Change detection:** *v22+* `OnPush` is the default, so don't set it
  explicitly. On earlier versions, set `ChangeDetectionStrategy.OnPush` on new
  components.
- Host bindings and listeners go in the decorator's `host: {}` object, not
  `@HostBinding` / `@HostListener`.
- Native control flow `@if` / `@for` (always with a stable `track`) / `@switch`.
  Use `@defer` for below-the-fold or heavy UI.
- `[class.x]` / `[style.x]` bindings, not `ngClass` / `ngStyle`. Don't import
  `CommonModule`. Import only the pipes and directives used.
- **No expensive work in templates.** Derive with `computed()` or pure pipes.
- Small components may use inline templates. Otherwise keep `x.ts` / `x.html` /
  `x.scss` side by side with relative paths.
- Static images use `NgOptimizedImage` (`ngSrc`, with width and height or `fill`).
- Follow the project's naming style. *v20+* new projects use suffix-less "intent
  over role" names (`product-list.ts` → `ProductList`). See `angular-developer` →
  `references/naming-conventions.md`.

## 3. State and reactivity (signals-first)

- Local state: `signal()`. Derived: `computed()`. Writable state that resets from
  a source: `linkedSignal()`.
- Async data into state: `resource()` / `httpResource()` (check stability for
  your version), or `HttpClient` + `toSignal()`.
- **Store pattern:** a service holds a private writable `signal`, exposes it via
  `.asReadonly()` and computed selectors, and mutates only through named methods
  that use `set` / `update` (never `mutate`). Keep transformations pure.
- `effect()` is for side effects that leave Angular (logging, storage, third-party
  DOM, via `afterRenderEffect`), not for deriving state or syncing signals.
- RxJS remains right for event streams (websockets, debounced search, complex
  cancellation). Bridge with `toSignal` / `toObservable`, and prefer the
  `async` pipe or `toSignal` over manual `subscribe`. If you must subscribe, use
  `takeUntilDestroyed()`.
- Adopt a state library (NgRx SignalStore and similar) only if the project
  already uses one or the plan justifies it.

## 4. Dependency injection

- `inject()` instead of constructor injection.
- *v22+:* `@Service()` for new singleton services. Earlier versions use
  `@Injectable({ providedIn: 'root' })`.
- Configuration via `InjectionToken` + `provide*()` functions, not global constants.
- Scope providers deliberately: root for app-wide, route `providers` for feature
  scope, component `providers` only for per-instance state.

## 5. Forms

- *v22+* new forms use **Signal Forms** (`@angular/forms/signals`). Otherwise use
  typed **Reactive Forms**. Use template-driven forms only for trivial forms or to
  match existing code.
- Every control has a visible `<label>` and an accessible error message linked
  via `aria-describedby`. Validate on the server too.

## 6. HTTP, SSR and performance

- `provideHttpClient(withFetch(), withInterceptors([...]))`. Use functional
  interceptors and guards.
- **SSR / hydration safety:** no direct `window` / `document` / `localStorage`
  in code that runs on the server. Use `inject(DOCUMENT)`, `afterNextRender`,
  `isPlatformBrowser` checks, or browser-only `@defer` blocks. Don't assume
  globals (even `new Date()` differs between server and client renders).
- Keep bundle budgets in `angular.json` and treat budget errors as failures.
- Watch Core Web Vitals (load `core-web-vitals` / `web-performance` for audits).
  Use `@defer`, lazy routes, `NgOptimizedImage`, `track` in `@for`, and avoid
  layout shifts.
- Zoneless-ready code: update UI through signals, and don't rely on zone.js
  patching (for example, expecting a `setTimeout` or a third-party callback to
  trigger change detection by itself).

## 7. Accessibility (bar for every UI change)

- **Must pass AXE checks and meet WCAG 2.2 AA** (focus management, color
  contrast, keyboard operability, ARIA only where native semantics fail).
- Prefer native elements. For complex widgets, use Angular Aria / CDK a11y
  (`angular-developer` → `references/angular-aria.md`).
- Manage focus on route change and dialog open/close, and announce async updates
  (`LiveAnnouncer`). Details: `style-guide/accessibility.md`, `web-accessibility`.

## 8. PWA (when the app is installable or offline-capable)

- `ng add @angular/pwa`. Configure `ngsw-config.json` data and asset groups
  deliberately (freshness vs performance). Handle `SwUpdate.versionUpdates`
  with a user-visible reload prompt. Never cache authenticated API responses
  without a clear invalidation story.

## 9. Testing

- Use the project's runner. New CLI projects use **Vitest**. Test behavior
  through the DOM or component harnesses, not private members.
- Async-first and zoneless-friendly tests: `await fixture.whenStable()`.
  `provideHttpClientTesting()` for HTTP. `RouterTestingHarness` for routes.
- Details: `style-guide/testing.md`, `angular-developer` → `references/testing-fundamentals.md`,
  `references/component-harnesses.md`, `references/e2e-testing.md`.

## Style-guide routing (progressive disclosure)

Load **only** the guide that matches the file you're editing, plus the baseline
once per session:

| Editing | Load |
|---------|------|
| Any Angular work (once) | `style-guide/angular-baseline.md` |
| `*.ts` | `style-guide/typescript.md` |
| `*.html` (templates) | `style-guide/html-templates.md` |
| `*.scss` / `*.css` | `style-guide/scss.md` |
| UI semantics, ARIA, focus | `style-guide/accessibility.md` |
| `*.spec.ts`, e2e | `style-guide/testing.md` |

Paths are relative to the repository root where this boilerplate is installed.

## Verifier checklist

- [ ] Version-appropriate APIs (no `standalone: true` on v20+, no explicit OnPush
      on v22+, signal inputs, outputs and queries, `inject()`).
- [ ] Native control flow with `track`. No `ngClass` / `ngStyle` /
      `CommonModule`. No heavy template expressions.
- [ ] State via signals. No `mutate`. No effects used for derivation. No leaked
      subscriptions.
- [ ] Feature routes lazy. No cross-feature internal imports.
- [ ] SSR-safe (no unguarded browser globals) if the app uses SSR.
- [ ] AXE clean, WCAG AA, labels and focus handled.
- [ ] `ng build`, lint and tests pass, and the results are reported.
