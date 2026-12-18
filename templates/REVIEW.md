# Review policy

Project-owned: the agent kit wrote this file once and never overwrites it. Adjust
it to your team. Agents read it to decide how much process a change needs.

## Risk tiers

The planner proposes a tier; the user confirms or changes it before work starts.

| | Exploration | Routine | Critical |
|---|---|---|---|
| Typical change | spike, prototype, throwaway script, docs | feature, bug fix, refactor with tests | auth, payments, data migration, public API, crypto, anything hard to roll back |
| Artifacts in `docs/sdlc/<yyyy-mm-dd>-<slug>/` | none required | `intent.md`, `plan.md`, `verification.md` (`spec.md` if behavior changes) | all four |
| Plan approval by the user | yes | yes | yes |
| Verifier | optional | required | required |
| Review before merge | not mergeable as is; promote to routine first | one reviewer reads the diff and `verification.md` | two reviewers, one of them familiar with the area; security-basics checked explicitly |
| e2e tests | none | recommended by verifier, written by a human or QA | required before merge |

When unsure, take the higher tier.

## What a reviewer checks

1. The diff matches `plan.md`; anything extra is justified.
2. `verification.md` lists real commands with real results, and every finding is resolved or accepted.
3. Tests assert behavior and would fail without the change.
4. No secrets, no unrelated edits, no generated files edited by hand.
5. Findings that are out of scope become a new `intent.md`, not a growing PR.

## Plugging in a reviewer

The kit ships no CI files and no review bot. Whatever reviews your changes (a
teammate, or an automated review tool your team already uses) should be pointed at
this file and at the change's artifact folder. A reviewer needs only: the diff,
this policy, and `intent.md` / `plan.md` / `verification.md`. Record the outcome
in the "Review" section of `verification.md`.
