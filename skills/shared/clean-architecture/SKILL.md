---
name: clean-architecture
description: Architecture lens from "Clean Architecture" (R. C. Martin) - dependency rule, layers, SOLID, boundaries, component cohesion/coupling, frameworks as details. Use when planning a feature or system, choosing module structure, deciding where code belongs, or asked "how should I structure this", "where does this logic go", "is this too coupled".
metadata:
  kind: book-skill
  book: "Clean Architecture: A Craftsman's Guide to Software Structure and Design - Robert C. Martin (2017)"
  roles: planner
---

# Clean Architecture (book skill)

A thin, principle-level lens on *Clean Architecture* by Robert C. Martin. It holds
the principles and a topic map, not the book. Catalog entry: `references/books/INDEX.md`.

**Role:** **Planner / Architect.** Use it when turning requirements into a structure:
modules, layers, boundaries and dependency direction. Implementers consult it only
to answer "where does this code belong?". Line-level quality belongs to `clean-code`.

**Precedence:** fit the framework and the existing codebase. Angular, SwiftUI and
Jetpack each have idiomatic architectures (see the platform skills). Apply these
principles *within* them. Don't impose a textbook four-ring layout on a small
feature or a codebase that hasn't chosen it. Propose a boundary only when it pays
for itself.

## Core idea

Architecture is the shape of a system that keeps it **easy to change** at low
cost over its lifetime. Its goal is to keep options open by separating
**policy** (business rules) from **details** (UI, database, frameworks, devices,
delivery mechanism), with dependencies pointing toward policy.

## The dependency rule

Source-code dependencies point **inward only**, toward higher-level policy:

```
Frameworks & drivers (UI, DB, web, devices, external APIs)
  -> Interface adapters (controllers, presenters, gateways, view models)
    -> Use cases (application-specific business rules)
      -> Entities (enterprise-wide business rules)
```

- Inner rings know nothing about outer rings: no names, types, or data formats
  from outside.
- Data crosses a boundary as simple structures shaped for the inner ring, not
  ORM rows or HTTP request objects.
- When control flow must go outward (a use case needs to save something), invert
  the dependency. The inner ring declares an interface (port), and the outer ring
  implements it (adapter).
- The number of rings is not sacred. The direction of the dependencies is.

## Principles

### SOLID (design principles, Part III)
- **SRP:** a module answers to one actor, so it has one reason to change.
- **OCP:** extend behavior by adding code, not modifying stable code. Shield
  high-level policy from low-level changes.
- **LSP:** substitutable implementations honor the contract callers depend on.
- **ISP:** don't make clients depend on methods they don't use.
- **DIP:** volatile concretions depend on stable abstractions, not the other way
  round. Use factories or DI at the edges.

### Component principles (Part IV)
- Cohesion: **REP** (the unit of reuse is the unit of release), **CCP** (group
  what changes together for the same reason), and **CRP** (don't force users to
  depend on things they don't need). Balance them by project maturity.
- Coupling: **ADP** (no cycles in the component dependency graph), **SDP**
  (depend in the direction of stability), and **SAP** (stable components should
  be abstract).

### Architecture (Part V)
- **Screaming architecture:** the top-level structure shows the *domain*
  ("orders", "billing"), not the framework ("controllers", "services").
- **Boundaries** separate things that change for different reasons and at
  different rates. Draw them between business rules and plugins (UI, DB, IO).
- **Humble object:** split hard-to-test behavior (UI rendering, DB access) into a
  thin humble part and a testable part. For example, a presenter or view model
  produces a plain view model, and the view just renders it.
- **Partial boundaries:** when a full boundary is premature, use a cheaper form
  (a strategy or facade, one-sided interfaces) and keep the option to complete it.
- **Main component:** the dirtiest, lowest-level component wires everything
  (config, DI, framework setup). Nothing depends on it.
- **Services are not an architecture by themselves.** Network separation doesn't
  guarantee decoupling, and the same dependency rules apply inside and across
  services.
- **Test boundary:** tests are the outermost ring. Test through stable APIs, not
  volatile internals, or every refactor breaks the suite.

### Details (Part VI)
- The **database**, the **web** and **frameworks** are details. Use them, but
  don't marry them. Keep framework annotations and base classes out of entities
  and use cases where the stack allows.
- Defer decisions about details until they are forced, and keep them reversible.

## Planner procedure

1. **Identify the policy.** What are the entities and use cases in domain
   language? Name them as the user would.
2. **Identify the details:** UI, persistence, external services, platform APIs.
3. **Place the boundaries.** For each detail, decide whether it needs a port. Ask
   whether it is likely to change, whether it needs a test double, and whether
   it is shared across use cases. If not, a direct dependency is fine. Say so in
   the plan.
4. **Check the dependency direction.** Sketch the module graph. There must be no
   cycles and no inner module importing an outer one.
5. **Fit the stack.** Map rings onto the platform's idiom: Angular
   (feature/domain/data folders, services as use cases or gateways,
   components as humble views); iOS (views humble, view models or observables
   with logic, repositories at the edge); Android (UI / domain / data layers,
   ViewModel as presenter).
6. **Record decisions** briefly in the plan: boundary, reason, and what would
   make you revisit it.

## Planning / review checklist

- [ ] Can you name the use cases from the folder structure alone?
- [ ] Do entities and use cases compile without UI, DB or framework imports
      (where the stack makes this practical)?
- [ ] Are external services behind interfaces owned by the inner ring?
- [ ] Is the component dependency graph acyclic?
- [ ] Do stable modules avoid depending on volatile ones?
- [ ] Is untestable UI or IO logic split behind a humble object?
- [ ] Is every boundary justified? Any boundary that isn't is ceremony to drop.

## Topic map (where to look in the book)

| Need | Part / chapter |
|------|----------------|
| Why architecture matters, behavior vs structure | Part I: What Is Design and Architecture?, A Tale of Two Values |
| Paradigms as discipline (structured, OO, functional) | Part II: Starting with the Bricks |
| SOLID | Part III: Design Principles |
| Component cohesion (REP/CCP/CRP) and coupling (ADP/SDP/SAP) | Part IV: Component Principles |
| Keeping options open, independence, decoupling modes | Part V: What Is Architecture?, Independence |
| Drawing boundaries, policy and level | Part V: Boundaries: Drawing Lines, Boundary Anatomy, Policy and Level |
| Entities and use cases | Part V: Business Rules |
| Domain-first structure | Part V: Screaming Architecture |
| The ring diagram and dependency rule | Part V: The Clean Architecture |
| Testable UI / IO splits | Part V: Presenters and Humble Objects |
| Cheaper boundaries | Part V: Partial Boundaries, Layers and Boundaries |
| Wiring, services, tests | Part V: The Main Component, Services: Great and Small, The Test Boundary |
| Embedded / hardware isolation | Part V: Clean Embedded Architecture |
| DB, web, frameworks as details | Part VI: Details |
| Package-by-feature vs ports-and-adapters vs layers | Part VI: The Missing Chapter |

Related skills: `pragmatic-programmer` (reversibility, orthogonality, tracer
bullets), `clean-code` (class-level SRP and boundaries), and the platform
architecture skills (`angular-best-practices`, `android-kotlin-architecture`,
`swiftui-pro`).
