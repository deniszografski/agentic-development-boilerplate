---
name: javascript-eloquent
description: JavaScript fundamentals via the book "Eloquent JavaScript" (Haverbeke, 4th ed.) - types, scope, closures, objects, async/promises, DOM, modules, Node. Use when writing or debugging plain JavaScript or JS semantics under TypeScript/Angular (equality, `this`, closures, event loop, promise chains), or asked "how does X work in JavaScript".
metadata:
  kind: book-skill
  book: "Eloquent JavaScript, 4th edition - Marijn Haverbeke (2024), https://eloquentjavascript.net/"
  roles: implementer, verifier
---

# JavaScript, via *Eloquent JavaScript*

This skill **depends on** *Eloquent JavaScript* (4th ed.) by Marijn Haverbeke as
its canonical JavaScript reference. The book is free online at
<https://eloquentjavascript.net/>. Its text is licensed CC BY-NC, so it is
**linked, not copied**. When a concept needs depth, open the matching chapter
below and apply its mental model. Catalog entry: `references/books/INDEX.md`.

For TypeScript-specific typing, load `typescript-best-practices`. For Angular, load
`angular-developer` and `angular-best-practices`.

## Working rules (apply always)

1. **Know the semantics, don't guess.** If behavior depends on coercion, `this`
   binding, hoisting, the event loop or prototype lookup, reason it out from the
   relevant chapter's model or verify with a tiny runnable snippet.
2. **Use modern syntax:** `const` by default, `let` when you need to rebind, never
   `var`. Use ES modules (`import`/`export`) and the project's module system.
3. **Use strict equality** (`===`, `!==`). Use `??` for null/undefined defaults
   (not `||` when `0`, `''` or `false` are valid) and `?.` for optional access.
4. **Prefer pure functions and higher-order array methods** (`map`, `filter`,
   `reduce`, `some`, `every`, `find`, `flatMap`) over manual index loops, unless
   performance or early exit argues otherwise. Don't mutate inputs.
5. **Classes and prototypes:** use `class` syntax and `#private` fields. Prefer
   composition over deep inheritance. Remember that methods lose `this` when
   detached, so use arrow functions or `.bind`.
6. **Errors:** throw `Error` (or subclasses), never strings. Catch only what you
   can handle and rethrow the rest. Use `finally` (or `using` where available)
   for cleanup.
7. **Async:** use `async`/`await` over raw promise chains. Always handle
   rejections. Run independent work concurrently with `Promise.all` /
   `Promise.allSettled`, not sequential awaits in a loop. Never mix callbacks and
   promises for the same operation.
8. **Regular expressions:** anchor them, prefer named groups, and know that `g`
   / `y` flags make a regex stateful (`lastIndex`). Comment non-trivial patterns.
9. **DOM and browser:** in frameworks, let the framework own the DOM (see the
   Angular skills). In vanilla JS, use event delegation, `textContent` over
   `innerHTML` for untrusted text, and `AbortController` to cancel fetches and
   remove listeners.
10. **Numbers:** floating point is inexact (`0.1 + 0.2`). Use integers (cents)
    for money, and `Number.isNaN` / `Number.isInteger` over the loose globals.

## Common pitfalls checklist

- [ ] `==` or implicit coercion in comparisons and arithmetic with strings
- [ ] `this` lost in callbacks or detached methods
- [ ] Closures over loop variables declared with `var`
- [ ] `forEach` with `async` callbacks (doesn't await). Use `for...of` or `Promise.all`
- [ ] Unhandled promise rejections, or a missing `await`
- [ ] Mutating shared arrays or objects (`sort`, `splice`, `reverse` mutate. Use
      `toSorted`, `toSpliced`, `toReversed`, or copy)
- [ ] `typeof null === 'object'`, and `Array.isArray` for arrays
- [ ] Floating-point money math
- [ ] Stateful global regex reused across calls

## Chapter map (when to read what)

| Topic you're dealing with | Chapter (4th ed.) |
|---------------------------|-------------------|
| Types, operators, coercion, `null` vs `undefined` | [1 Values, Types, and Operators](https://eloquentjavascript.net/01_values.html) |
| Bindings, control flow, `let`/`const` | [2 Program Structure](https://eloquentjavascript.net/02_program_structure.html) |
| Scope, closures, recursion, arrow functions | [3 Functions](https://eloquentjavascript.net/03_functions.html) |
| Objects, arrays, mutability, JSON, destructuring | [4 Data Structures: Objects and Arrays](https://eloquentjavascript.net/04_data.html) |
| `map`/`filter`/`reduce`, composition | [5 Higher-order Functions](https://eloquentjavascript.net/05_higher_order.html) |
| Prototypes, classes, `this`, getters, symbols, iterators, inheritance | [6 The Secret Life of Objects](https://eloquentjavascript.net/06_object.html) |
| Modeling state immutably (worked project) | [7 Project: A Robot](https://eloquentjavascript.net/07_robot.html) |
| Strict mode, testing, debugging, exceptions, `finally`, assertions | [8 Bugs and Errors](https://eloquentjavascript.net/08_error.html) |
| Regex syntax, groups, flags, `lastIndex` | [9 Regular Expressions](https://eloquentjavascript.net/09_regexp.html) |
| ES modules, packages, CommonJS history | [10 Modules](https://eloquentjavascript.net/10_modules.html) |
| Callbacks, promises, `async`/`await`, generators, the event loop | [11 Asynchronous Programming](https://eloquentjavascript.net/11_async.html) |
| Parsing and evaluation (worked project) | [12 Project: A Programming Language](https://eloquentjavascript.net/12_language.html) |
| How JS runs in the browser, HTML, sandboxing | [13 JavaScript and the Browser](https://eloquentjavascript.net/13_browser.html) |
| DOM tree, querying, creating nodes, layout, styling | [14 The Document Object Model](https://eloquentjavascript.net/14_dom.html) |
| Event handlers, propagation, default actions, timers, debouncing | [15 Handling Events](https://eloquentjavascript.net/15_event.html) |
| Game loop, rendering, state (worked project) | [16 Project: A Platform Game](https://eloquentjavascript.net/16_game.html) |
| Canvas 2D, SVG | [17 Drawing on Canvas](https://eloquentjavascript.net/17_canvas.html) |
| HTTP, `fetch`, forms, local storage | [18 HTTP and Forms](https://eloquentjavascript.net/18_http.html) |
| App state + UI components without a framework (worked project) | [19 Project: A Pixel Art Editor](https://eloquentjavascript.net/19_paint.html) |
| Node.js, `fs`, HTTP server, streams | [20 Node.js](https://eloquentjavascript.net/20_node.html) |
| Long polling, full-stack app (worked project) | [21 Project: Skill-Sharing Website](https://eloquentjavascript.net/21_skillsharing.html) |

Use the chapter to **understand and explain**, then write code that follows the
project's conventions. Don't paste book text or exercises into the codebase.
