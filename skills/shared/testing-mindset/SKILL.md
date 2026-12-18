---
name: testing-mindset
description: Verify-before-done discipline - discover the real check commands, pick the right test level, write behavior-focused tests, reproduce bugs with a failing test first, report results honestly. Use before declaring a task complete, when fixing a bug, adding a feature or tests, or asked "is it done", "add tests", "flaky test".
metadata:
  kind: original
  roles: implementer, verifier
---

# Testing mindset

**A task isn't done until you've seen it work, or you've said clearly what you
couldn't verify.**

## 1. Discover the real commands (don't guess)

Look before running anything:

| Stack | Where to look | Typical commands |
|-------|---------------|------------------|
| Angular / TS | `package.json` scripts, `angular.json` | `npm run lint`, `npx tsc --noEmit`, `ng test` (Vitest/Karma/Jest per project), `ng build`, `npx playwright test` |
| Ionic / Capacitor | `package.json`, `capacitor.config.ts`, `ionic.config.json` | same as Angular, plus `npx cap sync`, then the native build below |
| iOS | `*.xcodeproj` / `*.xcworkspace`, `Package.swift`, `Makefile`, `fastlane/` | `xcodebuild test -scheme <S> -destination '<sim>'`, `swift test` |
| Android | `build.gradle(.kts)`, `gradle/libs.versions.toml` | `./gradlew lint test`, `./gradlew connectedAndroidTest` (needs a device), `./gradlew assembleDebug` |

Also check `README`, `CONTRIBUTING.md`, CI workflows (`.github/workflows/`) and
`Makefile`. CI is the source of truth for what "green" means.

**Don't start long-running dev servers** (`ng serve`, `ionic serve`, emulators)
unless the user asks or the verification really needs one. Then stop the process
you started when you're done.

## 2. Pick the right level

- **Unit:** pure logic, reducers, pipes, mappers, validators, use cases. Fast and
  many.
- **Integration / component:** a component with its template and real child
  components, a service with a fake HTTP backend, a repository with an in-memory DB.
- **End-to-end:** a few critical user journeys (log in, checkout). Slow, so keep
  them few.
- Test at the lowest level that can catch the bug. Add a higher-level test only
  for wiring that lower levels can't see.

## 3. Write good tests

- Test **behavior through public APIs**, not implementation details (private
  methods, internal state, exact call counts on internals).
- One concept per test. Arrange-act-assert. Name tests as specifications
  (`returns empty list when user has no orders`).
- Deterministic: no real network, no real clock, no random without a seed, no
  order dependence. Inject or fake them.
- Prefer fakes and real in-memory collaborators over deep mock chains.
- For UI, query by role, label and text (what users perceive), not by CSS
  classes. Include accessibility assertions where the stack supports them.
- Cover edges: empty, one, many, boundary values, invalid input, error paths,
  cancellation, concurrency.

## 4. Bugs: reproduce first

1. Reproduce the bug: get the actual error, logs and steps.
2. Write a test that fails for the right reason.
3. Fix with the smallest change that makes it pass.
4. Run the surrounding suite to catch regressions.
5. If you can't reproduce it, say so. Don't ship a speculative fix as a confirmed one.

## 5. Flaky tests

Never "fix" flakiness with retries or longer sleeps alone. Find the shared
state, timing assumption, unawaited promise or ordering dependency. Use the
framework's waiting primitives (`await expect(...)`, `fakeAsync`/`whenStable`,
`XCTestExpectation` / `confirmation`, `runTest` / `advanceUntilIdle`).

## 6. Definition of done (report this)

Before saying a task is complete, state:
- [ ] Which checks you ran (exact commands) and their results.
- [ ] Which new or changed tests cover the change.
- [ ] Anything you could **not** verify (no simulator or device, needs
      credentials, slow e2e suite), and how the user can verify it.
- [ ] Any check that failed, with its output. Never report "all tests pass" if
      you didn't run them.

Platform testing skills: `angular-developer` (testing-fundamentals,
component-harnesses, router-testing, e2e-testing references), `webapp-testing`
(Playwright), `swift-concurrency-pro` (async testing), `android-kotlin-architecture`
and `compose-expert` (Compose / ViewModel tests).
Related: `clean-code` (F.I.R.S.T., tests as production code), `pragmatic-programmer`
(test to code, property-based testing, don't program by coincidence).
