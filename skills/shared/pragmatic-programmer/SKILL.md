---
name: pragmatic-programmer
description: Craft habits from "The Pragmatic Programmer" (Hunt & Thomas) - DRY, orthogonality, ETC, reversibility, tracer bullets, design by contract, crash early, estimating. Use for planning, implementing, debugging or verifying where judgment matters - "duplicate logic", "how decoupled", "spike vs build", "estimate this", "should this fail loudly".
metadata:
  kind: book-skill
  book: "The Pragmatic Programmer: Your Journey to Mastery, 20th Anniversary Edition - David Thomas & Andrew Hunt (2019)"
  roles: planner, implementer, verifier
---

# The Pragmatic Programmer (book skill)

A thin, habit-level lens on *The Pragmatic Programmer* by David Thomas and Andrew
Hunt. It holds paraphrased habits and a topic map, not the book or its tip list.
Catalog entry: `references/books/INDEX.md`.

**Roles:** use it lightly in all three.
- **Planner:** ETC, reversibility, tracer bullets, estimating, requirements.
- **Implementer:** DRY, orthogonality, contracts, crash early, no coincidence.
- **Verifier:** broken windows, assertive checks, "does it actually work, and do
  we know why?"

## The meta-principle: ETC (Easier To Change)

Good design is whatever makes the code easier to change later. When two options
look equal, pick the one that is easier to change. When you can't tell, pick the
one that is easier to *replace*. Every other habit below serves this one.

## Habits

### Responsibility and attitude
- Own outcomes. When something goes wrong, offer options, not excuses. Tell the
  user plainly what failed and what you'd do next.
- **Don't live with broken windows.** Fix or flag small rot (a failing test, a
  hack, a misleading name) as soon as you see it, because neglect accelerates
  decay. In agent terms: report it, and fix it if it's in scope.
- Make quality a requirement you discuss, not a constant. "Good enough" is a
  conscious, stated trade-off.
- Be a catalyst: deliver a small working slice, then grow it.

### Design
- **DRY:** every piece of *knowledge* has one authoritative representation.
  It's about knowledge, not identical text. Two lines that look alike but encode
  different rules are *not* duplication. Watch for duplication across code,
  docs, schemas, config and tests.
- **Orthogonality:** changes in one component shouldn't ripple into unrelated
  ones. Test it by asking, "if this requirement changes, how many modules do I touch?"
- **Reversibility:** no decision is final. Hide vendors, databases and frameworks
  behind interfaces so you can change your mind cheaply.
- **Decoupling:** avoid train-wreck call chains, global state and inheritance
  used for code sharing ("inheritance tax"). Prefer interfaces, delegation,
  mixins/traits and composition.
- **Transforming programming:** model work as a pipeline of data transformations
  where it fits.
- **Configuration:** externalize values that change by environment, but don't
  turn the code into an undocumented config-driven interpreter.

### Approach
- **Tracer bullets:** for uncertain end-to-end work, build a thin but real,
  production-quality path through all layers first, then fill it in. Keep it.
- **Prototypes:** to answer a specific question (UI feel, algorithm, performance),
  build throwaway code, learn, and *discard*. State up front which one you're
  building.
- **Estimating:** give ranges with units that match their precision ("2-4 days",
  not "26.5 hours"), state your assumptions, and refine as you learn. Iterate the
  schedule with the code.
- **Don't outrun your headlights:** take small steps, get feedback, and adjust.
  Avoid speculative designs for a far future.

### Defensive coding ("pragmatic paranoia")
- **Design by contract:** state preconditions, postconditions and invariants.
  Be strict in what you accept and promise as little as you can.
- **Crash early / dead programs tell no lies:** when the impossible happens, fail
  loudly near the cause instead of limping on with corrupt state.
- **Assertive programming:** if it "can't happen", assert it. Don't use
  assertions for real error handling, and don't put side effects in them.
- **Balance resources:** whoever allocates a resource releases it, in reverse
  order, using the language's scoped constructs (`try/finally`, `using`, `defer`,
  `use {}`).

### While coding
- **Don't program by coincidence.** Know *why* the code works. Don't rely on
  undocumented behavior or on accidents of the current environment. If a fix
  works and you don't know why, you're not done.
- **Listen to your lizard brain.** When something feels wrong or hard, stop and
  find out why (prototype, rubber-duck, re-read the requirement).
- **Algorithm speed:** estimate big-O, then measure on realistic data.
- **Refactor early and often**, in small steps, with tests.
- **Test to code:** tests are the first client of your API. Use property-based
  tests for invariants.
- **Naming:** names express intent and get updated when the intent changes.
- **Stay safe:** minimize attack surface, least privilege, secure defaults, and
  apply security patches promptly (see `security-basics`).

### Tools and debugging
- Keep knowledge in plain text, use version control for everything, automate
  repetitive steps, and keep a daybook (or a scratch log).
- **Debugging:** fix the problem, not the blame. Reproduce first, write a failing
  test, read the actual error message, and check your assumptions ("select isn't
  broken"). Explain the bug to someone, even a duck.

### Before and around the project
- **Requirements are learned, not gathered.** Work with the user. Document policy
  separately from requirements. Find the real constraints of an "impossible"
  puzzle.
- Work together (pairing, mobbing) and ship continuously. Agility is a feedback
  loop, not a ceremony.
- Delight users: understand the expectations behind the requirement.
- Sign your work: take pride in it, and own it.

## Quick application by role

| Role | Ask yourself |
|------|--------------|
| Planner | What's the ETC choice? Which decisions must stay reversible? Tracer bullet or prototype? What range is the estimate, and what are its assumptions? |
| Implementer | Is this knowledge already represented somewhere (DRY)? Does this change ripple (orthogonality)? Do I know why it works? Are contracts and assertions in place? |
| Verifier | Any broken windows left? Does it fail loudly on bad input? Do the tests cover the contract, not the implementation? |

## Topic map (20th anniversary edition; per the publisher's table of contents)

| Chapter | Topics |
|---------|--------|
| 1 A Pragmatic Philosophy | It's Your Life; The Cat Ate My Source Code; Software Entropy; Stone Soup and Boiled Frogs; Good-Enough Software; Your Knowledge Portfolio; Communicate! |
| 2 A Pragmatic Approach | The Essence of Good Design (ETC); DRY—The Evils of Duplication!; Orthogonality; Reversibility; Tracer Bullets; Prototypes and Post-it Notes; Domain Languages; Estimating |
| 3 The Basic Tools | The Power of Plain Text; Shell Games; Power Editing; Version Control; Debugging; Text Manipulation; Engineering Daybooks |
| 4 Pragmatic Paranoia | Design by Contract; Dead Programs Tell No Lies; Assertive Programming; How to Balance Resources; Don't Outrun Your Headlights! |
| 5 Bend, or Break | Decoupling; Juggling the Real World; Transforming Programming; Inheritance Tax!; Configuration |
| 6 Concurrency | Breaking Temporal Coupling; Shared State Is Incorrect State!; Actors and Processes; Blackboards |
| 7 While You Are Coding | Listen to Your Lizard Brain; Programming by Coincidence; Algorithm Speed; Refactoring; Test to Code; Property-Based Testing; Stay Safe Out There; Naming Things |
| 8 Before the Project | The Requirements Pit; Solving Impossible Puzzles; Working Together; The Essence of Agility |
| 9 Pragmatic Projects | Pragmatic Teams; Coconuts Don't Cut It; Pragmatic Starter Kit; Delight Your Users; Pride and Prejudice |

Related skills: `clean-code`, `clean-architecture`, `testing-mindset`,
`git-workflow`, `security-basics`.
