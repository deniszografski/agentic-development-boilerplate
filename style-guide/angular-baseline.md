# Angular baseline

Load once per Angular session. File-type guides build on this:
[typescript.md](typescript.md) · [html-templates.md](html-templates.md) ·
[scss.md](scss.md) · [accessibility.md](accessibility.md) · [testing.md](testing.md).

The reasoning behind each rule lives in the `angular-best-practices` skill. API
details live in `angular-developer`. Project conventions override this file.

## Defaults for new code

| Area | Default | Version note |
|------|---------|--------------|
| Components | Standalone; omit `standalone: true` | v20+ default |
| Change detection | `OnPush` (omit the setting) | default v22+; set explicitly below v22 |
| Inputs / outputs | `input()`, `input.required()`, `output()`, `model()` | v17.1+ / v17.2+ |
| Queries | `viewChild()`, `viewChildren()`, `contentChild()`, `contentChildren()` | |
| DI | `inject()`; `@Service()` for singletons | `@Service` v22+; else `providedIn: 'root'` |
| Host | `host: {}` in decorator | not `@HostBinding`/`@HostListener` |
| Control flow | `@if`, `@for (...; track ...)`, `@switch`, `@defer` | not `*ngIf`/`*ngFor` |
| State | `signal`, `computed`, `linkedSignal`, `resource`/`httpResource` | no `mutate` |
| Forms | Signal Forms | v22+; else typed Reactive Forms |
| Images | `NgOptimizedImage` (`ngSrc`) | not for base64 data URIs |
| Routing | Lazy `loadComponent` / `loadChildren`; functional guards/resolvers | |
| HTTP | `provideHttpClient(withFetch(), withInterceptors([...]))` | functional interceptors |

## Folder layout

```
src/app/
  core/                 # app-wide singletons: auth, http interceptors, error handler, layout shell
  shared/               # presentational components, pipes, directives, utils (no feature imports)
  features/
    <domain>/
      <domain>.routes.ts
      pages/            # routed container components
      components/       # feature-local presentational components
      data/             # API clients, DTOs, mappers
      state/            # signal stores for this feature
  app.config.ts
  app.routes.ts
```

- Features must not import another feature's internals.
- One exported concept per file. File name matches the class
  (`product-list.ts` → `ProductList`, or `product-list.component.ts` →
  `ProductListComponent` if the project keeps suffixes).

## File checklist (every Angular file you touch)

- [ ] Matches the project's existing naming and structure.
- [ ] Uses the version-appropriate APIs from the table above.
- [ ] Has no unused imports. Templates import only what they use.
- [ ] Builds (`ng build`) and lints clean.
