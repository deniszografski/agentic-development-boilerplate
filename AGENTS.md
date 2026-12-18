<!-- agent-kit:begin -->
# Agent operating contract

Always-on instructions for coding agents (Cursor reads this file; Claude Code
imports it from `CLAUDE.md`). Keep it short: depth lives in skills and style guides.

## Stack

- **Web:** JavaScript, TypeScript, **Angular**. React/Next are not the default
  web stack here.
- **Mobile:** **Ionic + Capacitor** (Angular flavor), **native iOS** (Swift /
  SwiftUI), **native Android** (Kotlin / Jetpack Compose). React Native, Expo and
  Flutter are out of scope. Don't suggest them.

## Working rules

1. **Understand before changing.** Read the relevant code and the project's own
   conventions first. They override generic guidance.
2. **Plan before any code change.** Skip this only if the user says so. Pipeline:
   1. **Confirm** the task in one line ("Start planning: <task>?") and wait.
   2. **Tier.** The `planner` proposes a risk tier (exploration, routine,
      critical; see `REVIEW.md`). The user confirms or changes it.
   3. **Intent / spec.** Write `intent.md` (and `spec.md` if the tier or behavior
      needs it) in `docs/sdlc/<yyyy-mm-dd>-<slug>/`. Templates: the kit's
      `templates/sdlc/`.
   4. **Plan.** Run the `planner`. Show its complete output, not a summary. Ask the
      user its open questions and never answer them yourself. Send answers back to
      the planner (resume it, or rerun with the previous plan) until none are
      open. Change no code until the user explicitly approves.
   5. **Save** the approved plan as `plan.md` in that folder.
   6. **Implement.** Run the `implementation-agent` with the `plan.md` path. Relay
      its questions without answering them and show its summary in full.
   7. **Verify.** Run the read-only `verifier`. If it returns findings, send them
      to the implementation-agent and verify again, at most two rounds, then
      ask the user. Save its report as `verification.md`.
   8. **Review** per `REVIEW.md` for the tier. Findings outside the change become
      a new intent.

   Without subagent support, follow each agent's instructions yourself. Never
   commit: the user checks and commits manually.
3. **Don't invent APIs, flags or packages.** Check the installed version
   (`package.json`, Gradle catalogs, `Package.swift` / Xcode settings) and the
   matching skill or docs.
4. **Minimal, focused diffs.** Preserve user edits and formatting. Don't revert
   changes you didn't make. Note unrelated issues instead of fixing them.
5. **Verify before done.** Run the project's lint, type check, tests and build
   for what you touched. Report the exact commands and results, including
   failures and anything you couldn't run.
6. **Don't start long-running processes** (`ng serve`, `ionic serve`,
   emulators, watchers) unless asked. Stop what you start.
7. **Never commit secrets.** Commit or push only when asked. No destructive git
   commands without confirmation.
8. **Ask** when a decision is the user's to make (new dependency, schema change,
   public API change, deleting data).

## Skills: load on demand

Skills are exposed via `.claude/skills/`. Load the ones that
match the task. Don't paste them into context wholesale.

| Task | Load |
|------|------|
| Planning / architecture | `clean-architecture`, `pragmatic-programmer` |
| Implementing / refactoring | `clean-code`, `pragmatic-programmer`, plus platform skills |
| Verifying / reviewing | `clean-code` (review lens), `testing-mindset`, plus platform test guidance |
| Git, commits, PRs | `git-workflow` |
| Input, auth, storage, secrets | `security-basics` |
| Angular | `angular-best-practices` → `angular-developer` (+ `angular-new-app` for new apps) |
| JS / TS | `javascript-eloquent`, `typescript-best-practices` |
| Web UI quality, a11y, performance | `frontend-design`, `web-accessibility`, `core-web-vitals`, `web-performance`, `webapp-testing` |
| Ionic / Capacitor | `ionic-angular`, `ionic-expert`, `ionic-app-development`, `ionic-app-creation`, `capacitor-app-development`, `capacitor-angular`, `capacitor-plugins` |
| iOS native | `swiftui-pro`, `swift-concurrency-pro` |
| Android native | `compose-expert`, `android-kotlin-architecture` |

Path-scoped rules (`.cursor/rules/`, `.claude/rules/`) point you to the right
skill and to the matching `style-guide/` file when you open matching files.
Load only the style guide for the file type you're editing.

## Project layer

Owned by the project; kit updates never touch it. It overrides kit guidance.

- Build, lint and test commands: the "Project commands" section of this file,
  outside the managed block.
- Domain and architecture notes: `docs/agents/`.
- Project rules (same format as kit rules): `docs/agents/rules/*.md`, rendered
  by the kit's `sync.py` for Claude Code and Cursor.
<!-- agent-kit:end -->

## Project commands

Commands for working on this boilerplate itself (not installed into projects):

- `python3 scripts/sync.py` regenerates `.claude/` and `.cursor/` (`--check` verifies).
- `python3 scripts/validate.py` lints the kit (includes `sync.py --check`).
- `python3 -m unittest discover -s tests -v` runs the installer tests.
