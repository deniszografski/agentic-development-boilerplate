# Agentic development boilerplate

A reusable **agent harness** (skills, rules, style guides, operating contract)
that you copy into a project so **Cursor** and **Claude Code** work the same
way on it. It is not an app.

**Stacks covered**

- **Shared:** craft and architecture (built on *Clean Code*, *Clean
  Architecture* and *The Pragmatic Programmer*), git/PR workflow, security
  basics, and a testing mindset.
- **Web:** JavaScript, TypeScript, **Angular** (official Angular skills plus
  team guardrails and file-type style guides), and web UI quality, accessibility,
  performance and Playwright testing. React/Next are **not** the web default.
- **Mobile:** **Ionic + Capacitor** (Angular flavor), **native iOS**
  (SwiftUI, Swift Concurrency) and **native Android** (Jetpack Compose,
  Kotlin architecture). **React Native, Expo and Flutter are out of scope.**

Workflow (Planner → Implementer → Verifier, with risk tiers and saved artifacts):
the **planner**, **implementation-agent** and **verifier** subagents implement
rule 2 in `AGENTS.md`. See [`workflows/README.md`](workflows/README.md).

## Layout

```text
AGENTS.md                 always-on operating contract + skill routing (Cursor reads it; Claude imports it)
CLAUDE.md                 Claude Code entry: @AGENTS.md + Claude specifics
SOURCES.md                attribution: vendored vs original, licenses, what was left out and why
references/books/INDEX.md books the book-skills depend on (catalog only, no book text)

skills/                   CANONICAL skills (Agent Skills format: <name>/SKILL.md)
  shared/                 clean-code, clean-architecture, pragmatic-programmer,
                          git-workflow, security-basics, testing-mindset
  web/                    javascript-eloquent, typescript-best-practices, angular-best-practices,
                          angular-developer, angular-new-app, frontend-design, webapp-testing,
                          web-accessibility, core-web-vitals, web-performance
  mobile/ionic/           ionic-expert, ionic-app-development, ionic-angular, ionic-app-creation,
                          capacitor-app-development, capacitor-angular, capacitor-plugins
  mobile/ios/             swiftui-pro, swift-concurrency-pro
  mobile/android/         compose-expert, android-kotlin-architecture

style-guide/              Angular file-type guides, loaded only for matching files
                          (angular-baseline, typescript, html-templates, scss, accessibility, testing)
rules/                    CANONICAL path-scoped rules (thin pointers to skills/style guides)
agents/                   CANONICAL subagents (planner, implementation-agent, verifier); see agents/README.md
hooks/                    Claude Code hooks (guard_bash, guard_paths, opt-in stop_checks); stdlib Python
templates/                sdlc/ artifact templates, REVIEW.md and project notes (seeded into projects)

.claude/skills/           GENERATED: one link per skill -> skills/**/<name>  (Claude Code; Cursor reads it too)
.claude/rules/            GENERATED from rules/ (paths: frontmatter)
.claude/agents/           GENERATED from agents/ (Claude Code fields: tools, model)
.claude/settings.json     minimal team defaults (deny reading secret files)
.cursor/rules/            GENERATED from rules/ (.mdc: description / globs / alwaysApply)
.cursor/agents/           GENERATED from agents/ (Cursor fields: model, readonly)

scripts/vendor.py         re-vendor upstream skills at pinned commits (with patches)
scripts/sync.py           regenerate .claude/ and .cursor/ adapters (--source / --out also work inside a project)
scripts/validate.py       lint skills, rules, links, licenses, scope, manifest, budget, adapter drift (--target for a project)
scripts/install.py        install / update / status of the kit in a project, by profile
profiles.json             which skills, rules, style guides and agents each profile ships
VERSION                   kit version recorded in a project's .agent-sync.json
tests/test_install.py     installer tests (python3 -m unittest discover -s tests -v)
workflows/README.md       the loop, artifacts, risk tiers, verifier contract, hooks (+ metrics.md)
```

**Edit only the canonical trees** (`skills/`, `rules/`, `agents/`, `style-guide/`,
root docs). Everything under `.claude/skills`, `.claude/rules`, `.claude/agents`,
`.cursor/rules` and `.cursor/agents` is generated.

## How the two tools see it

| | Cursor | Claude Code |
|---|---|---|
| Always-on | `AGENTS.md` | `CLAUDE.md` → `@AGENTS.md` |
| Skills | `.claude/skills/` (Cursor loads it for compatibility) | `.claude/skills/<name>/SKILL.md` |
| Path-scoped rules | `.cursor/rules/**/*.mdc` (`globs`) | `.claude/rules/**/*.md` (`paths:`) |
| Subagents | `.cursor/agents/*.md` (`readonly`) | `.claude/agents/*.md` (`tools`) |

Skills are **not** duplicated into `.cursor/skills/` by default, because Cursor
would then list each skill twice.

**Check once per machine:** type `/` in Cursor's agent chat and look for, say,
`clean-code`. If no skills appear, Cursor isn't following the symlinks or
isn't reading `.claude/skills/`. Run `python3 scripts/sync.py --copy` (real
folders instead of symlinks). If they still don't appear, add `--cursor-skills`
as well. Claude Code is documented to follow symlinked skill folders.

The progressive-disclosure chain: `AGENTS.md` (short, always loaded) → a
path-scoped rule fires when you open, say, a `*.html` file → it points to
`style-guide/html-templates.md` and the `angular-best-practices` skill → the
skill points to `angular-developer`'s API references. The agent loads only what
the task touches.

## Install into a project

This repository is the central source. A project receives a trimmed copy of the
kit in `.agent-kit/` plus generated adapters, chosen by **profile**. Requirements:
`git` and Python 3.9+ (stdlib only). Everything runs from a local checkout; there
is no network access.

| Profile | Ships |
|---------|-------|
| `shared` (always) | clean-code, clean-architecture, pragmatic-programmer, git-workflow, security-basics, testing-mindset, the `planner` and `implementation-agent` subagents |
| `angular-web` | JavaScript, TypeScript, Angular, web UI quality, accessibility, performance, Playwright, the style guides |
| `ionic` | Ionic + Capacitor skills and rules (pulls in `angular-web`) |
| `ios` | SwiftUI and Swift Concurrency |
| `android` | Compose and Kotlin architecture |

Profiles are listed in [`profiles.json`](profiles.json) and combine freely.

```bash
# from a checkout of this repository
python3 scripts/install.py install /path/to/project --profiles angular-web,ionic
python3 scripts/install.py install /path/to/project --profiles ios --dry-run   # preview, writes nothing
```

Then **commit `.agent-kit/`, `.claude/` and `.cursor/`** in the project: the
whole team and CI get the same agent setup without running anything. The
installer never commits.

What the installer writes in the project:

| Path | Class | Updates |
|------|-------|---------|
| `.agent-kit/**` (skills, rules, agents, style guides, `sync.py`, `validate.py`, `SOURCES.md`) | managed | overwritten when unedited, see below |
| the block between `<!-- agent-kit:begin -->` and `<!-- agent-kit:end -->` in `AGENTS.md` and `CLAUDE.md`, and the marked block in `.gitignore` | managed | replaced; the rest of those files is yours |
| `.claude/**`, `.cursor/**` | generated by `.agent-kit/scripts/sync.py` | regenerated, never edit |
| `.claude/settings.json` | merged | permissions are unioned, your keys are kept; the kit's hooks (commands under `.agent-kit/hooks/`) are added or refreshed |
| `REVIEW.md` (risk-tier policy), `docs/agents/notes.md`, the "Project commands" stub of a new `AGENTS.md` | seeded once | never overwritten |
| `docs/agents/**` (including `docs/agents/rules/`), `docs/sdlc/**`, everything else | project-owned | never touched |

The always-on `AGENTS.md` block lists only the skills of the installed profiles,
and fails validation above 8,000 characters (kit part).

**Project layer.** Put build, lint and test commands under "Project commands" in
`AGENTS.md` (outside the managed block), domain notes in `docs/agents/`, and
project rules in `docs/agents/rules/*.md` (same format as `rules/`: a
`description` plus `alwaysApply: true` or `globs`). `sync.py` renders those rules
for both tools into `rules/project/`. Every project rule needs frontmatter;
a rule without it makes `install` / `update` stop before writing anything, naming the file.

**Hooks (Claude Code).** `.agent-kit/hooks/` blocks the agent's commit and push
and edits to generated adapters and secret files. An opt-in Stop hook runs the
kit validation before the agent stops: add `--stop-hook` to `install` or `update`
(`--no-stop-hook` turns it off; the choice is recorded in `options.stop_hook`).
Cursor hooks are not generated; see [`workflows/README.md`](workflows/README.md).

**Existing files.** If the project already has `AGENTS.md`, `CLAUDE.md` or
`.gitignore`, only the marked block is added; the rest stays as it is. An
existing file inside `.agent-kit/` that the installer did not create is never
overwritten unless you pass `--force`.

## Update

```bash
git -C /path/to/this/checkout pull
python3 scripts/install.py status /path/to/project            # what would change
python3 scripts/install.py update /path/to/project --dry-run
python3 scripts/install.py update /path/to/project            # same profiles
python3 scripts/install.py update /path/to/project --profiles angular-web,ionic,ios   # add or drop profiles
```

`.agent-sync.json` in the project records the kit version, the profiles and a
sha256 for every managed file. For each file:

- unedited locally: overwritten with the new version;
- edited locally, unchanged upstream: your edit is kept;
- edited locally **and** changed upstream: your file is kept and the upstream
  version is written next to it as `<file>.new`; the update exits with status 2 and
  prints `CONFLICT`. Merge the `.new` file by hand and delete it;
- removed upstream or by dropping a profile: deleted only if you never edited it
  (an edited file stays and becomes yours).

After installing, check the project with
`python3 .agent-kit/scripts/validate.py --target .` (lock versus disk, adapters,
routing table, style-guide references, always-on budget). Regenerate the adapters
after adding a project rule with
`python3 .agent-kit/scripts/sync.py --source .agent-kit --out .`.

- **Windows / no symlinks:** targets use real copies (`copy: true` in `.agent-sync.json`).
  Inside this repository itself `python3 scripts/sync.py --copy` does the same.

## Everyday use

- **Cursor:** open the project. `AGENTS.md` and matching `.cursor/rules` apply
  automatically, and skills show up for the agent (and via `/` in chat).
- **Claude Code:** run `claude` in the project. `CLAUDE.md` (and `AGENTS.md`
  through the import) load at start, skills are listed and invocable as
  `/<skill-name>`, and rules load when matching files are read.
- Ask naturally ("add a lazy-loaded orders feature", "review this Compose
  screen"). The skill descriptions are written so the agent picks the right ones.
- **Code changes start with a plan you shape.** The agent confirms the task with
  you and runs the read-only `planner` subagent. Then it asks you the plan's open
  questions and has the planner revise the plan with your answers, repeating until
  nothing is open. No code changes until you approve.

## Maintaining

| Task | Steps |
|------|-------|
| Add an original skill | Create `skills/<area>/<name>/SKILL.md` (`name` = folder name, plus a trigger-rich `description`), add a row to `AGENTS.md` if it's a primary route, then `sync.py` + `validate.py` |
| Add or modify a rule | Edit `rules/**.md` (see [`rules/README.md`](rules/README.md)), then `sync.py` + `validate.py` |
| Add or modify a subagent | Edit `agents/<name>.md` (see [`agents/README.md`](agents/README.md)), then `sync.py` + `validate.py` |
| Vendor another upstream skill | Add a manifest entry (repo, pinned SHA, path, excludes, patches) in `scripts/vendor.py`, run it, add a row to `SOURCES.md`, then `sync.py` + `validate.py` |
| Update vendored skills | Bump the SHA(s) in `scripts/vendor.py`, run `python3 scripts/vendor.py`, review `git diff`, fix any patch it reports as no longer matching |
| Add a skill, rule, style guide or agent | Also list it in a profile in `profiles.json` (`validate.py` fails if an item belongs to no profile or to two) |
| CI | Run `python3 scripts/validate.py` (it includes `sync.py --check`) and `python3 -m unittest discover -s tests` |

Never hand-edit a vendored skill folder (one that contains `SOURCE.md`). Put the
change in `scripts/vendor.py` as a patch so it survives updates.

## Scope notes

- Web stack = **JavaScript / TypeScript / Angular**. React and Next skills are
  intentionally absent.
- Mobile = **Ionic (+ Capacitor)**, **native iOS**, **native Android**. Expo,
  React Native and Flutter skills are excluded, and `validate.py` fails if one appears.
- Book skills contain paraphrased principles and chapter maps only. See
  [`references/books/INDEX.md`](references/books/INDEX.md).
- Licensing and provenance of every vendored skill: [`SOURCES.md`](SOURCES.md).
