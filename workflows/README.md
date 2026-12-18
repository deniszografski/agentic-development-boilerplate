# Workflow: intent to reviewed change

Working rule 2 in [`AGENTS.md`](../AGENTS.md) is the contract the agents follow.
This page explains it. The three subagents are [`planner`](../agents/planner.md),
[`implementation-agent`](../agents/implementation-agent.md) and
[`verifier`](../agents/verifier.md).

## The loop

```
confirm task -> planner proposes tier -> user confirms tier
  -> intent.md (+ spec.md as the tier needs)
  -> planner drafts plan <-> user answers questions -> user approves
  -> parent saves plan.md
  -> implementation-agent -> verifier (max 2 rounds) -> review per REVIEW.md
  -> findings outside the change become a new intent
```

A subagent cannot talk to the user in either tool, so the **parent agent**
relays: it shows each agent's complete output, asks the user its questions, and
never answers them itself. Nothing is committed by an agent; the user checks and
commits manually.

| Role | Responsibility | Skills | Output |
|------|----------------|--------|--------|
| Planner | Turn requirements into a plan with the user; propose the risk tier. Read-only | `clean-architecture`, `pragmatic-programmer`, platform skills | Plan in six sections |
| Implementer | Execute the saved `plan.md` in small, test-backed steps | `clean-code`, `pragmatic-programmer`, platform skills | Implementation summary |
| Verifier | Check the change against the plan. Read-only | `testing-mindset`, `clean-code` (review lens), `security-basics` | Verdict report |

## Artifacts

Each change gets a folder `docs/sdlc/<yyyy-mm-dd>-<slug>/` (project-owned; the
installer never touches `docs/sdlc/`). Templates live in the kit's `templates/sdlc/`
(`.agent-kit/templates/sdlc/` in a project).

| File | Written by | Purpose |
|------|-----------|---------|
| `intent.md` | parent agent with the user | why, outcome, scope, constraints |
| `spec.md` | parent agent with the user | testable behavior and acceptance criteria |
| `plan.md` | parent agent, from the planner's approved output | what will be done; the last step is the verification commands |
| `verification.md` | parent agent, from the verifier's report | commands run, findings, review outcome |

## Risk tiers

The planner proposes a tier and the user confirms it. The policy table is
[`templates/REVIEW.md`](../templates/REVIEW.md), seeded as `REVIEW.md` in each
project (never overwritten).

| Tier | Artifacts | Verifier | Review before merge |
|------|-----------|----------|---------------------|
| exploration | none required | optional | not mergeable as is |
| routine | intent, plan, verification (spec if behavior changes) | required | one reviewer |
| critical | all four | required | two reviewers, security checked explicitly |

## Verifier contract

- **Input:** artifact folder, implementation summary, risk tier, round number.
- **Checks:** runs the plan's verification commands, compares the diff to the plan,
  test quality (`testing-mindset`), platform test guidance, `security-basics`.
- **Output:** a verdict (**Accept**, **Return to implementer**, **Needs your
  decision**), commands run with real results, findings, recommended e2e tests,
  follow-up intents, questions.
- **Never:** edits files, commits, writes e2e tests, or decides for the user.
- **Limit:** at most **two** verifier -> implementer rounds. If round 2 still returns
  findings, the parent agent stops and asks the user.

## Planner flow and plan format

1. Ask before planning: confirm the task in one line.
2. The `planner` subagent is read-only and starts with a clean context.
3. The parent shows the whole plan and asks the open questions; the planner may
   recommend an option, the user decides.
4. Answers go back to the planner until no questions are open; the user then
   approves explicitly. No code changes before that.

Plan header: status, risk tier, artifact folder, changes since the last version.
Sections: 1 approach, 2 files affected, 3 steps (the last lists the exact
verification commands), 4 risks, 5 open questions, 6 decisions so far.

Calling an agent explicitly: in Cursor, `/planner` or "use the planner
subagent"; in Claude Code, `@agent-planner` or "use the planner subagent". The same
works for `verifier` and `implementation-agent`.

## Hooks (Claude Code only)

Hooks enforce a few rules mechanically. They are Python scripts in [`hooks/`](../hooks)
(installed as `.agent-kit/hooks/`) registered in `.claude/settings.json`:

| Hook | Event / matcher | Effect |
|------|-----------------|--------|
| `guard_bash.py` | PreToolUse, `Bash` | blocks the agent's git commit and git push (exit code 2). Set `AGENT_KIT_ALLOW_GIT_WRITE=1` when starting the agent to switch it off |
| `guard_paths.py` | PreToolUse, `Edit\|Write\|MultiEdit\|NotebookEdit` | blocks edits to generated files in `.claude/` and `.cursor/` and to secret files (`.env*`, keystores, `secrets/`) |
| `stop_checks.py` | Stop, **opt-in** | after kit-related changes, runs `validate.py` and keeps the agent working if it fails. Enable with `install.py install\|update <target> --stop-hook`; recorded as `options.stop_hook` |

All three are fail-open: unreadable input or an internal error allows the action.
Guards are best effort, not a security boundary; the `deny` entries in
`.claude/settings.json` (Read, Edit and Write on secret files) back them up.

**Cursor limits.** The Cursor hooks documentation could not be confirmed (the page
fetched at the expected URL described a different product), so no Cursor hooks are
generated. In Cursor the same rules apply through `AGENTS.md`, the generated rules
and the subagent prompts only; nothing blocks a commit mechanically.

## Resolved questions

- **Plan location:** approved plans are saved as `docs/sdlc/<date>-<slug>/plan.md`.
- **Handoff contract:** the implementation summary format (agent file) and the
  verifier contract above.
- **Loop limit:** two verifier -> implementer rounds, then the user decides.
- **Hooks:** commit and path guards by default, kit validation on stop opt-in.

See [`metrics.md`](metrics.md) for how to tell whether the loop is working.
