---
name: typescript-best-practices
description: TypeScript typing discipline for Angular, Ionic and Node - strict settings, unknown over any, narrowing, discriminated unions, readonly, generics, utility types, satisfies, typing API data. Use when writing or reviewing .ts files, fixing type errors, designing types, or asked "how should I type this", "fix this TS error", "is any okay here".
metadata:
  kind: original
  roles: implementer, verifier
---

# TypeScript best practices

Grounded in the official TypeScript Handbook (<https://www.typescriptlang.org/docs/handbook/>)
and Angular's TypeScript guidance. The project's `tsconfig.json` and ESLint config
take precedence. Read them first.

## Compiler baseline

Expect, and for new projects recommend, `"strict": true` plus:
`noImplicitOverride`, `noImplicitReturns`, `noFallthroughCasesInSwitch`,
`noPropertyAccessFromIndexSignature`, `exactOptionalPropertyTypes` (if the team
accepts it), `noUncheckedIndexedAccess` (strongly recommended), `useUnknownInCatchVariables`
(part of strict). In Angular, also `strictTemplates`, `strictInjectionParameters`,
`strictInputAccessModifiers` in `angularCompilerOptions`.

**Never weaken compiler settings to make an error go away.** Fix the types.

## Rules

### Inference and annotation
- Let TypeScript infer locals and obvious returns. Annotate **public API
  boundaries**: exported functions' parameters and return types, class public
  members, and module-level constants whose type isn't obvious.
- Use `satisfies` to check an object against a type without widening it
  (`const routes = [...] satisfies Routes`).
- Use `as const` for literal tuples and lookup tables.

### `any`, `unknown`, assertions
- No `any`. Use `unknown` for genuinely unknown data and narrow it. If `any` is
  truly needed (an untyped third-party API), confine it to one wrapper and
  comment why.
- Avoid `as` assertions. Each one is a claim the compiler can't check. Prefer
  narrowing, type guards (`x is T`) and assertion functions (`asserts x is T`).
- Avoid the non-null assertion `!`. Handle `null`/`undefined` explicitly, or
  restructure so the value is definitely assigned.
- No `@ts-ignore`. If unavoidable, use `@ts-expect-error` with a reason.

### Modeling
- **Discriminated unions** for state and variants, with exhaustive `switch` and
  a `never` check:
  ```ts
  type Load<T> =
    | { status: 'idle' }
    | { status: 'loading' }
    | { status: 'success'; data: T }
    | { status: 'error'; error: string };

  function assertNever(x: never): never { throw new Error(`Unhandled: ${JSON.stringify(x)}`); }
  ```
- Make impossible states unrepresentable. Prefer a union over several optional
  booleans.
- Use string literal unions (or `as const` objects) instead of `enum`. Avoid
  `namespace`. Both emit runtime code and complicate tree-shaking.
- `interface` for object shapes that may be extended or implemented, `type` for
  unions, intersections, mapped and conditional types. Be consistent with the project.
- Prefer `readonly` properties and `ReadonlyArray<T>` / `readonly T[]` for data
  you don't intend to mutate.
- Use branded types for IDs that must not mix (`type UserId = string & { readonly __brand: 'UserId' }`)
  when the domain warrants it.

### Generics and utility types
- Add generics only when a type relationship exists between inputs and outputs.
  Constrain them (`<T extends HasId>`). Don't add unused type parameters.
- Reach for built-ins (`Partial`, `Required`, `Pick`, `Omit`, `Record`,
  `ReturnType`, `Awaited`, `NonNullable`) before writing custom mapped types.
- Keep type-level cleverness proportional. If a type needs a paragraph to
  explain, simplify it.

### Boundaries
- Data from the network, storage, URLs, `postMessage` and JSON parse is
  `unknown` until validated. Validate at the boundary (a schema library the
  project already uses, or hand-written guards) and map it to domain types.
- Keep DTO types (API shape) separate from domain or view-model types when they
  differ, and map between them in one place.

### Functions and errors
- Prefer optional parameters or an options object over overload soup.
- `catch (e)` gives `unknown`. Narrow with `e instanceof Error` before reading
  `.message`.
- Return types for async functions: `Promise<T>`. Never return a floating
  promise. Await it or explicitly `void` it with a reason.

### Style
- Use `import type { X }` for type-only imports (or the project's
  `verbatimModuleSyntax` setting).
- Name types in PascalCase, values in camelCase, and constants in camelCase or
  UPPER_SNAKE per project. No `I` prefix on interfaces unless the codebase uses it.

## Review checklist

- [ ] No new `any`, `as` casts, `!` assertions or `@ts-ignore` without a stated reason.
- [ ] External data validated and narrowed at the boundary.
- [ ] Unions used for variant state, and switches exhaustive.
- [ ] Public functions have explicit parameter and return types.
- [ ] No enums or namespaces introduced (unless it's the project convention).
- [ ] `tsc --noEmit` (or `ng build`) passes with no new warnings.

Related: `javascript-eloquent` (runtime semantics under the types),
`angular-best-practices`, `style-guide/typescript.md`.
