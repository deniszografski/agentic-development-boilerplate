# TypeScript style (Angular `*.ts`)

Load when editing `*.ts` (not `*.spec.ts`; that's [testing.md](testing.md)).
General typing rules: `typescript-best-practices` skill. Baseline: [angular-baseline.md](angular-baseline.md).

## Component class

```ts
@Component({
  selector: 'app-order-list',
  imports: [OrderRow, CurrencyPipe],
  templateUrl: './order-list.html',
  styleUrl: './order-list.scss',
  host: { class: 'order-list', '(keydown.escape)': 'clearSelection()' },
})
export class OrderList {
  // 1. injected dependencies
  private readonly orders = inject(OrderStore);

  // 2. inputs / outputs / models / queries
  readonly customerId = input.required<CustomerId>();
  readonly selected = output<OrderId>();

  // 3. state and derived state
  protected readonly filter = signal('');
  protected readonly visible = computed(() =>
    this.orders.byCustomer(this.customerId()).filter(o => o.title.includes(this.filter())),
  );

  // 4. event handlers / methods used by the template
  protected select(id: OrderId): void { this.selected.emit(id); }
  protected clearSelection(): void { /* ... */ }
}
```

- Member order: injections → inputs/outputs/queries → state → lifecycle hooks
  → methods.
- Members used only by the template are `protected`. Inputs, outputs and
  public API are `readonly`. Everything else is `private`.
- No logic in constructors beyond field initialization. Use `afterNextRender`
  for DOM work, and lifecycle hooks only when signals can't express it.
- No manual `subscribe` without `takeUntilDestroyed()`. Prefer `toSignal`.

## Services and stores

```ts
@Service() // v22+; earlier: @Injectable({ providedIn: 'root' })
export class OrderStore {
  private readonly api = inject(OrderApi);
  private readonly state = signal<readonly Order[]>([]);

  readonly all = this.state.asReadonly();
  readonly count = computed(() => this.state().length);

  byCustomer(id: CustomerId) { return this.state().filter(o => o.customerId === id); }
  add(order: Order): void { this.state.update(list => [...list, order]); }
}
```

- One responsibility per service: API client, store, or domain logic.
- API clients return typed domain models. Map DTOs in `data/` and validate
  unknown JSON at the boundary.
- Config via `InjectionToken<T>` + a `provideX()` function.

## Types

- Strict mode, no `any`, no `!`, no `enum` (use literal unions), no `namespace`.
- Discriminated unions for view state (`idle | loading | success | error`).
- `import type` for type-only imports.

## Routing files

```ts
export const ORDER_ROUTES: Routes = [
  { path: '', loadComponent: () => import('./pages/order-list-page').then(m => m.OrderListPage) },
  { path: ':id', loadComponent: () => import('./pages/order-detail-page').then(m => m.OrderDetailPage),
    canActivate: [authGuard] },
];
```

- Functional guards and resolvers (`CanActivateFn`, `ResolveFn`). Enable
  `withComponentInputBinding()` and read route params as `input()`s.
