# Rules (canonical source)

Thin, path-scoped pointers that tell the agent **which skill or style guide to
load** for the files it is touching. They hold no style guides themselves:
deep content lives in `skills/` and `style-guide/` (progressive disclosure).

The always-on operating contract lives in [`AGENTS.md`](../AGENTS.md), which both
tools read. It is not repeated here.

## Format

```markdown
---
description: One line saying what the rule is for (shown to Cursor's agent).
globs:
  - "**/*.ts"
  - "**/*.tsx"
alwaysApply: false
---

Rule body: 3-10 lines, pointing at skills / style-guide files.
```

- Every rule must have a `description`, plus **either** `alwaysApply: true`
  **or** at least one glob. Claude Code has no "agent-requested" rule type, so a
  rule without globs would load in every session there.
- Use one glob per list item. Avoid brace expansion (`*.{kt,kts}`) for
  portability between the two tools.

## Generated adapters (don't edit these)

`python3 scripts/sync.py` renders each `rules/<path>.md` to:

| Tool | Output | Frontmatter |
|------|--------|-------------|
| Cursor | `.cursor/rules/<path>.mdc` | `description`, `globs` (comma-separated), `alwaysApply` |
| Claude Code | `.claude/rules/<path>.md` | `paths:` list. Omitted for `alwaysApply: true`, which Claude loads at launch |

`python3 scripts/validate.py` fails if the adapters drift from this folder.
