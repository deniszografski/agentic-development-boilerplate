---
name: clean-code
description: Code-level lens from "Clean Code" (R. C. Martin) - naming, small functions, comments, formatting, error handling, classes, code smells. Use when implementing or refactoring, naming things, splitting long functions, reviewing a diff for readability ("clean this up", "refactor", "code review", "code smell").
metadata:
  kind: book-skill
  book: "Clean Code: A Handbook of Agile Software Craftsmanship - Robert C. Martin (2008)"
  roles: implementer, verifier
---

# Clean Code (book skill)

A thin, principle-level lens on *Clean Code* by Robert C. Martin. It holds the
principles and a topic map, not the book. Catalog entry: `references/books/INDEX.md`.

**Roles**
- **Implementer:** apply these while writing and refactoring.
- **Verifier:** use the review checklist at the end as a readability lens. It is
  not a second architecture pass; architecture belongs to `clean-architecture`.

**Precedence:** the project's own conventions, linters, formatters and framework
style guides win over this skill. Use it to fill gaps and to explain *why* a change
reads better. Do not rewrite working code only to match the book.

## Core idea

Code is read far more often than it is written, so optimize for the next reader.
Leave every module a little cleaner than you found it (the "Boy Scout rule"), but
stay inside the scope of the task. Note unrelated cleanups; don't do them.

## Principles

### Names
- A name reveals intent. If it needs a comment to explain it, rename it.
- Avoid disinformation (`accountList` that is not a list) and noise words
  (`data`, `info`, `manager`, `processor`, `theThing`, `a`/`the` prefixes).
- Make meaningful distinctions. `getActiveAccount` vs `getActiveAccountInfo` is
  not a distinction.
- Use pronounceable, searchable names. Scope length to name length: short names
  for tiny scopes, descriptive names for wide ones.
- Classes and types are nouns. Functions and methods are verbs or verb phrases.
- Pick one word per concept (`fetch` *or* `get` *or* `retrieve`) and keep it.
- Use solution-domain terms (pattern, algorithm, data-structure names) for
  technical concepts and problem-domain terms for business concepts.
- No type or scope encodings (Hungarian notation, `m_` prefixes, `I` prefixes),
  unless the codebase's convention requires them.

### Functions
- Small, then smaller. A function does **one thing** at **one level of
  abstraction**. If you can extract a meaningfully named function from it, it
  was doing more than one thing.
- Read top-down: each function is followed by the ones it calls (the "stepdown
  rule").
- Few arguments. Zero to two is ideal. Three needs a reason. More means you need
  a parameter object.
- No flag (boolean) arguments. They mean the function does two things, so split it.
- No hidden side effects. A function named `checkPassword` must not also start a session.
- Command-query separation: a function either changes state or answers a
  question, not both.
- Prefer exceptions or result types over returned error codes, and keep the
  error-handling path in its own function.
- Don't repeat yourself. Duplication is the root of many smells (see
  `pragmatic-programmer` for DRY in full).

### Comments
- A comment is often an apology for unclear code. First try to say it in code
  (a better name, an extracted function, an explaining variable).
- Good comments: legal headers, intent or rationale ("why"), warnings of
  consequences, clarifying an external API you can't change, TODOs with an owner,
  and public API docs.
- Bad comments: redundant restatement, misleading or stale text, mandated
  boilerplate (javadoc on every getter), journal or changelog comments,
  commented-out code (delete it, version control remembers), position markers,
  closing-brace comments.

### Formatting
- Follow the project formatter. Where it is silent: related code stays vertically
  close, concepts are separated by blank lines, variables are declared near their
  use, and callers sit above callees.
- Keep files and lines a size a reader can hold in their head.

### Objects and data structures
- Objects hide data and expose behavior. Data structures expose data and have no
  behavior. Don't build hybrids that do half of each.
- **Law of Demeter:** a method talks to its immediate collaborators, not to
  strangers reached through them. `a.getB().getC().doThing()` is a "train wreck",
  so tell `a` what you need instead.
- Choose deliberately: objects make adding new types easy, and data structures
  plus functions make adding new operations easy.

### Error handling
- Use exceptions (or the language's idiomatic error type), not error codes and
  sentinel values.
- Write the try/catch (or result-handling) structure first, because it defines
  the transaction scope.
- Give errors context: what operation failed and why.
- Define error types by how callers handle them. Wrap third-party errors at the
  boundary.
- Don't return null and don't pass null. Prefer empty collections, optionals or
  special-case objects.

### Boundaries (third-party code)
- Wrap third-party APIs behind your own interface so their types don't leak
  through your codebase.
- Write learning tests that pin the behavior you rely on, so upgrades fail loudly.
- For an API that doesn't exist yet, code against the interface you *wish* you
  had, then adapt.

### Unit tests
- Test code is production code: same care, same readability.
- One concept per test. Build-operate-check (arrange-act-assert) structure.
- **F.I.R.S.T.:** Fast, Independent, Repeatable, Self-validating, Timely.
- TDD's discipline: don't write production code without a failing test, and
  don't write more test or code than needed to pass.

### Classes
- Small, measured by responsibilities, not lines. A class has one reason to
  change (Single Responsibility).
- High cohesion: most methods use most fields. Low cohesion means a hidden
  second class.
- Organize for change: open for extension, closed for modification. Depend on
  abstractions, not concretions.

### Systems and emergence
- Separate constructing a system from using it (factories, DI, a `main` that wires).
- Kent Beck's four rules of simple design, in priority order: runs all the
  tests, contains no duplication, expresses the programmer's intent, and
  minimizes classes and methods.

### Concurrency
- Keep concurrency code separate from other code. Limit shared data. Prefer
  copies and independent threads of work. Know your library's thread-safety
  guarantees.

## Implementer procedure

1. Before editing, read the surrounding code and match its conventions.
2. Write the change so it works and is tested.
3. Refactor in small, test-backed steps: rename, extract function, extract
   class, introduce parameter object, replace flag argument, wrap boundary.
4. Stop when the change reads cleanly. Leave unrelated smells as notes for the user.

## Verifier review checklist

Flag only real problems, ranked by impact:
- [ ] Names reveal intent, and there are no misleading or noise names.
- [ ] Functions do one thing at one level of abstraction. No flag args, no
      hidden side effects.
- [ ] Argument count is reasonable, and long parameter lists use objects.
- [ ] No duplicated logic introduced.
- [ ] Comments explain *why*. No commented-out code, no stale comments.
- [ ] Errors carry context. No swallowed exceptions, no new null returns.
- [ ] Third-party types don't leak past a boundary wrapper.
- [ ] Tests exist for the change, are readable, and test one concept each.
- [ ] Law of Demeter respected (no train wrecks across module boundaries).

## Smells and heuristics quick list (Ch. 17, paraphrased)

Comments that are redundant or obsolete · build or test that needs more than one
step · functions with too many args, output args, flag args or dead code ·
duplication · code at the wrong level of abstraction · base classes that know
their derivatives · feature envy · selector arguments · obscured intent ·
misplaced responsibility · inappropriate static · magic numbers (use named
constants) · unencapsulated conditionals · negative conditionals · functions that
do more than one thing · hidden temporal couplings · inconsistency · clutter ·
artificial coupling · long import lists · poorly named or mis-scoped variables ·
tests that are insufficient, skipped or slow.

## Topic map (where to look in the book)

| Need | Chapter |
|------|---------|
| Why clean code matters | 1 Clean Code |
| Naming | 2 Meaningful Names |
| Function design | 3 Functions |
| Comment policy | 4 Comments |
| Layout and file organization | 5 Formatting |
| Objects vs data structures, Law of Demeter | 6 Objects and Data Structures |
| Exceptions, null handling | 7 Error Handling |
| Wrapping third-party code, learning tests | 8 Boundaries |
| Test quality, F.I.R.S.T. | 9 Unit Tests |
| SRP, cohesion, organizing for change | 10 Classes |
| Construction vs use, DI, cross-cutting concerns | 11 Systems |
| Simple design rules | 12 Emergence |
| Concurrency defense | 13 Concurrency (+ Appendix A) |
| Worked refactorings | 14 Successive Refinement, 15 JUnit Internals, 16 Refactoring SerialDate |
| Smell catalog | 17 Smells and Heuristics |

Related skills: `pragmatic-programmer` (DRY, orthogonality, design by contract),
`clean-architecture` (boundaries above the class level), `testing-mindset`.
