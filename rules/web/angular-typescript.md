---
description: Angular/TypeScript source files - load the Angular guardrails and the TypeScript style guide.
globs:
  - "**/*.ts"
alwaysApply: false
---

For TypeScript in an **Angular workspace** (`angular.json` present):

1. Read `style-guide/angular-baseline.md` (once per session) and `style-guide/typescript.md`.
2. Apply the `angular-best-practices` skill. Detect the Angular version in
   `package.json` first. Use `angular-developer` for API details.
3. Typing rules come from `typescript-best-practices`, and JS semantics from
   `javascript-eloquent`.
4. In Ionic or Capacitor projects (`@ionic/angular` / `@capacitor/core` in
   `package.json`), also load `ionic-angular` / `capacitor-angular`.

For non-Angular TypeScript, apply only `typescript-best-practices`.
For `*.spec.ts`, the tests rule applies as well.
