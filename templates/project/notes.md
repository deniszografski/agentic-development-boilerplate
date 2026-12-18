# Agent notes for this project

Project-owned: kit updates never touch `docs/agents/`.

Put domain and architecture notes here and link them from `AGENTS.md`. Project
rules (same format as kit rules: `description` plus `alwaysApply: true` or
`globs`; a file without frontmatter fails the next sync) go in `docs/agents/rules/*.md`; the kit's `sync.py` renders them for
Claude Code and Cursor under `rules/project/`.

Change artifacts (intent, spec, plan, verification) live in `docs/sdlc/`; the
review policy is `REVIEW.md` at the project root.
