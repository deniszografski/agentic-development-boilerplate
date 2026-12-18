# Testing style (Angular `*.spec.ts` and e2e)

Load when editing tests. Principles: `testing-mindset` skill. Angular APIs:
`angular-developer` → `references/testing-fundamentals.md`,
`references/component-harnesses.md`, `references/router-testing.md`,
`references/e2e-testing.md`. Browser automation: `webapp-testing`.

## Runner and layout

- Use the project's runner. New Angular CLI projects use **Vitest**. Don't
  migrate runners as a side effect of a task.
- `x.spec.ts` sits next to `x.ts`. E2E specs live in the project's e2e folder.

## Unit and component tests

- **Test behavior, not implementation.** Interact through the DOM or a component
  harness, and assert on rendered output and emitted outputs. Don't test private
  members or call lifecycle hooks by hand.
- **Async-first and zoneless-friendly:** after acting, `await fixture.whenStable()`
  (or use the harness, which waits for you). Avoid `fakeAsync` / `tick` in new
  zoneless tests unless the project standardizes on them.
- **Set inputs** with `fixture.componentRef.setInput('name', value)`.
- **HTTP:** `provideHttpClient()` + `provideHttpClientTesting()`. Assert with
  `HttpTestingController`, and `verify()` in `afterEach`.
- **Routing:** `RouterTestingHarness` with real route configs.
- **Dependencies:** provide fakes via `TestBed.configureTestingModule({ providers: [...] })`.
  Prefer small hand-written fakes over deep spy chains.
- **Signals and stores:** test stores as plain classes via `TestBed.inject`. Call
  methods, then read signals. For effects, `TestBed.tick()` flushes them.
- **Queries:** by role or label (Testing Library or harnesses) over CSS selectors.
  Add a `data-testid` only when no accessible query exists.

```ts
it('shows an empty state when the customer has no orders', async () => {
  const fixture = TestBed.createComponent(OrderList);
  fixture.componentRef.setInput('customerId', 'c-1' as CustomerId);
  await fixture.whenStable();

  expect(fixture.nativeElement.textContent).toContain('No orders');
});
```

## E2E (Playwright)

- Cover only critical journeys. Use role-based locators (`getByRole`,
  `getByLabel`) and web-first assertions (`await expect(locator).toBeVisible()`).
  Never use fixed sleeps.
- Isolate data per test (seed through the API or fixtures). Tests must run in any order.
- Add an AXE check (`@axe-core/playwright`) on key pages.

## Done means

Run the affected spec files plus the full unit suite if it's fast. Report the
exact commands and results. See `testing-mindset` §6.
