# Agents (canonical source)

Subagents for the Planner → Implementer → Verifier workflow (see
[`workflows/README.md`](../workflows/README.md)). Each file is one subagent: YAML
frontmatter, then the system prompt.

| Agent | Role |
|-------|------|
| [`planner.md`](planner.md) | Writes the implementation plan before any code change. Read-only. |
| [`implementation-agent.md`](implementation-agent.md) | Implements the approved plan. Writes code, never commits, no e2e tests. |
| [`verifier.md`](verifier.md) | Checks the change against the saved plan, returns a verdict. Read-only, recommends e2e tests, never commits. |

## Format

```markdown
---
name: planner                 # must match the file name
description: When to use it   # both tools read this to decide when to delegate
model: inherit                # both tools
tools: Read, Grep, Glob, Bash # Claude Code only (Cursor subagents inherit the parent's tools)
readonly: true                # Cursor only (no file edits, no state-changing shell commands)
---

System prompt.
```

## Generated adapters (don't edit these)

`python3 scripts/sync.py` renders each `agents/<name>.md` and keeps only the
fields each tool understands:

| Tool | Output | Frontmatter |
|------|--------|-------------|
| Claude Code | `.claude/agents/<name>.md` | `name`, `description`, `tools`, `model` |
| Cursor | `.cursor/agents/<name>.md` | `name`, `description`, `model`, `readonly`, `is_background` |

Cursor also reads `.claude/agents/`, but `.cursor/agents/` takes precedence for
the same name, so it doesn't list the agent twice.

Claude Code has no read-only switch. Leaving out `Edit` and `Write` stops direct
file edits, but `Bash` can still write files, so the prompt forbids it. That
guarantee is weaker than Cursor's `readonly`.
