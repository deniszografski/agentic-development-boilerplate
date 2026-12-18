<!-- agent-kit:begin -->
@AGENTS.md

Kit skills, rules and subagents are generated into `.claude/`; edit their
sources (the `skills/`, `rules/` and `agents/` folders of the kit), not the
generated copies. Project-owned guidance lives in `docs/agents/` and
`docs/agents/rules/`.
<!-- agent-kit:end -->

## Claude Code specifics (boilerplate maintenance)

- Skills are exposed as `.claude/skills/<name>`, generated from `skills/`.
  To change a skill, edit its file under `skills/`, not the path under
  `.claude/skills/`. In copy mode those files are regenerated and your edit is lost.
- Path-scoped rules load from `.claude/rules/` when you touch matching files.
  They are generated from `rules/`, so edit those and run `python3 scripts/sync.py`.
- Subagents (e.g. `planner`) load from `.claude/agents/`, generated from
  `agents/`. Edit `agents/<name>.md` and run `python3 scripts/sync.py`.
- After changing anything under `skills/`, `rules/` or `agents/`, run
  `python3 scripts/validate.py`.
- Installing or updating a project: `scripts/install.py` (see README.md).
