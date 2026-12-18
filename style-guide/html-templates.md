# HTML template style (Angular `*.html`)

Load when editing component templates. Also load [accessibility.md](accessibility.md)
for any interactive UI. Baseline: [angular-baseline.md](angular-baseline.md).

## Rules

- **Native control flow only:** `@if` / `@else`, `@for (item of items(); track item.id)`
  with `@empty`, `@switch` / `@case`, `@let` for local aliases.
  - `track` uses a stable identity (`id`), never `$index` for mutable lists.
- **Signals are called** in templates (`count()`). Don't call methods that
  allocate or compute (filter, sort, map, `new Date()`). Use `computed()` or a
  pure pipe.
- **Bindings:** `[class.active]="isActive()"`, `[style.width.px]="w()"`,
  `[attr.aria-expanded]="open()"`. No `ngClass` / `ngStyle`.
- **Events:** `(click)="select(item.id)"`. Handlers are one call, not inline
  logic. Use key filters like `(keydown.enter)`.
- **Two-way binding** only with `model()` inputs or form APIs: `[(value)]="query"`.
- **Self-closing tags** for components without content: `<app-avatar [user]="u" />`.
- **Images:** `<img ngSrc="..." width="..." height="..." alt="..." />`, with
  `priority` for the LCP image.
- **`@defer`** for heavy or below-the-fold blocks, with `@placeholder`
  (reserving size to avoid CLS) and `@loading` / `@error` when useful.
- **No `[innerHTML]` with untrusted content.** Never use `bypassSecurityTrust*`
  on user data (see `security-basics`).
- **Pipes:** built-ins imported individually (`DatePipe`, `CurrencyPipe`,
  `AsyncPipe`). Custom pipes must be pure.
- Keep templates shallow. Extract a child component when a block has its own
  state or more than about 40 lines.

## Example

```html
<section class="orders" aria-labelledby="orders-title">
  <h2 id="orders-title">Orders</h2>

  <label for="order-filter">Filter</label>
  <input id="order-filter" type="search" [value]="filter()" (input)="filter.set($any($event.target).value)" />

  @if (store.loading()) {
    <app-spinner label="Loading orders" />
  } @else {
    <ul>
      @for (order of visible(); track order.id) {
        <li><app-order-row [order]="order" (open)="select(order.id)" /></li>
      } @empty {
        <li>No orders match "{{ filter() }}".</li>
      }
    </ul>
  }
</section>
```

(Prefer a typed form control or Signal Form over `$any($event.target)` in real code.)
