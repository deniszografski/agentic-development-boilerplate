---
name: git-workflow
description: Git, commit and PR conventions for agents - branching from the default branch, small commits, Conventional Commits, never committing secrets, safe history operations, reviewer-friendly PR descriptions. Use when committing, branching, writing a commit message or PR description, resolving conflicts, rebasing, or asked to "commit", "open a PR", "squash".
metadata:
  kind: original
  roles: implementer, verifier
---

# Git workflow

Conventions for how an agent works with git in projects built on this boilerplate.
**Project rules override these.** Check `CONTRIBUTING.md`, the PR template,
commitlint config, and recent `git log` style before choosing a format.

## Ground rules (non-negotiable)

1. **Only commit or push when the user asks.** Finishing a task is not permission
   to commit.
2. **Never commit secrets** (`.env*`, keys, tokens, `credentials.json`, signing
   files such as `*.jks`, `*.p12`, `*.mobileprovision`, `google-services.json`
   with real keys). If one is already staged, stop and tell the user.
3. **Never rewrite shared history** (`push --force` to a shared branch, rebasing
   published commits) without explicit permission. If you must force-push your
   own branch, use `--force-with-lease`.
4. **Don't work on the default branch.** Create a branch first (for example
   `feat/<short-topic>`, `fix/<issue-id>-<topic>`).
5. **Don't bypass hooks** (`--no-verify`) unless the user asks. A failing hook is
   a signal, so fix the cause.
6. **No destructive commands without confirmation:** `reset --hard`, `clean -fdx`,
   `checkout -- .`, `branch -D`, `stash drop`. Look at what would be lost first.

## Before committing

- `git status` and `git diff --staged`: review exactly what will be committed.
- Stage deliberately (paths, or `git add -p`), not `git add -A` blindly.
- Exclude build output, IDE files, lockfile churn you didn't intend, and
  generated code that the project regenerates.
- Run the project's checks (lint, type check, tests, build) for the touched area.
  See `testing-mindset`.

## Commits

- **One logical change per commit.** Refactors, formatting and behavior changes
  go in separate commits when practical.
- Message format: **Conventional Commits**, unless the project uses something else:

  ```
  <type>(<optional scope>): <imperative summary, <= 72 chars>

  <body: what and why, not how. Wrap at ~72. Reference issues.>

  <footer: BREAKING CHANGE: ..., Closes #123, Co-authored-by: ...>
  ```

  Types: `feat`, `fix`, `refactor`, `perf`, `test`, `docs`, `build`, `ci`,
  `chore`, `style`, `revert`.
- Summary in imperative mood ("add", not "added"). No trailing period.
- Explain *why* in the body when the diff doesn't make it obvious.

## Branch hygiene

- Rebase your *local, unpublished* branch on the default branch to stay current.
  Merge instead if the branch is shared or the project prefers merges.
- Resolve conflicts by understanding both sides. Never pick "ours" or "theirs"
  wholesale without reading them. Re-run tests after resolving.
- Keep branches short-lived and focused on one change.

## Pull requests

PR description template:

```
## What
<1-3 sentences: the change, in user/reviewer terms>

## Why
<problem or issue link; context a reviewer needs>

## How
<key decisions, trade-offs, anything non-obvious; link the plan if one exists>

## Verification
<commands run and their results; screenshots for UI; devices/browsers tested>

## Risk & rollout
<migrations, flags, breaking changes, follow-ups>
```

- Keep PRs reviewable (roughly under 400 changed lines of real logic). Split
  stacked work.
- Report verification honestly. If a check failed or was skipped, say so with
  the output.
- Don't mention people with `@handle` unless you intend to notify them.

## Useful read-only commands

`git status`, `git diff`, `git diff --staged`, `git log --oneline -n 20`,
`git log -p -- <path>`, `git blame -L <a>,<b> <file>`, `git show <sha>`,
`git branch -vv`, `git remote -v`.

Related skills: `testing-mindset` (verify before you commit), `security-basics`
(secrets), `pragmatic-programmer` (small steps, version control everything).
