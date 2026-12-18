#!/usr/bin/env python3
"""Expose the canonical skills/, rules/ and agents/ trees to Claude Code and Cursor.

Canonical (edit these):              Generated (never edit):
  skills/<category>/.../<name>/        .claude/skills/<name>    (symlink or copy)
  rules/<path>.md                      .claude/rules/<path>.md  (paths: frontmatter)
                                       .cursor/rules/<path>.mdc (description/globs/alwaysApply)
  agents/<name>.md                     .claude/agents/<name>.md (name/description/tools/model)
                                       .cursor/agents/<name>.md (name/description/model/readonly/is_background)

Skills: Claude Code discovers only .claude/skills/<name>/SKILL.md (one level),
so the categorized tree is flattened. Cursor also reads .claude/skills/ for
compatibility, so by default skills are NOT duplicated into .cursor/skills/
(that would list every skill twice). Pass --cursor-skills to also populate
.cursor/skills/ (e.g. for Cursor setups without the compatibility loader).

Usage:
    python3 scripts/sync.py                  # symlinks (default)
    python3 scripts/sync.py --copy           # real copies (Windows / no-symlink setups)
    python3 scripts/sync.py --cursor-skills  # also write .cursor/skills/
    python3 scripts/sync.py --check          # exit 1 if adapters are out of date

    # In a project that has the kit installed under .agent-kit/ (see scripts/install.py):
    python3 .agent-kit/scripts/sync.py --source .agent-kit --out . --copy

--source is where skills/, rules/ and agents/ live and --out is where .claude/
and .cursor/ are written; both default to the repository root. When they differ,
project rules in <out>/docs/agents/rules/ are rendered too (into rules/project/).

The chosen options are remembered in .agent-sync.json so --check and later
runs reproduce the same layout.
"""

from __future__ import annotations

import argparse
import filecmp
import json
import os
import shutil
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # keep installed kits free of __pycache__
sys.path.insert(0, str(Path(__file__).resolve().parent))
import frontmatter  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
# Source tree (skills/, rules/, agents/) and output root (.claude/, .cursor/).
# Both default to the repository root; configure() changes them (--source / --out).
SRC = ROOT
OUT = ROOT
SKILLS = SRC / "skills"
RULES = SRC / "rules"
AGENTS = SRC / "agents"
STATE_FILE = OUT / ".agent-sync.json"
PROJECT_RULES_REL = Path("docs") / "agents" / "rules"
PROJECT_RULES_DIR = "project"
MARKER = "Generated from {src} by scripts/sync.py - edit the source, not this file."
# Frontmatter each tool understands, in output order. Other keys are dropped per tool.
AGENT_KEYS = {
    "claude": ("name", "description", "tools", "model"),
    "cursor": ("name", "description", "model", "readonly", "is_background"),
}
COPY_MARKER = ".synced-from"
IGNORE_NAMES = ("__pycache__", "*.pyc")


def configure(source: Path, out: Path) -> None:
    global SRC, OUT, SKILLS, RULES, AGENTS, STATE_FILE
    SRC, OUT = source.resolve(), out.resolve()
    SKILLS, RULES, AGENTS = SRC / "skills", SRC / "rules", SRC / "agents"
    STATE_FILE = OUT / ".agent-sync.json"


def display(path: Path) -> str:
    """Path shown in generated-file markers: relative to the output root."""
    try:
        return path.relative_to(OUT).as_posix()
    except ValueError:
        return path.as_posix()


def project_rules_enabled() -> bool:
    return SRC != OUT


def _is_junk(path: Path) -> bool:
    return "__pycache__" in path.parts or path.suffix == ".pyc"


# ---------------------------------------------------------------- discovery


def discover_skills() -> dict[str, Path]:
    """name -> canonical skill directory. Raises on duplicates."""
    found: dict[str, Path] = {}
    for skill_md in sorted(SKILLS.rglob("SKILL.md")):
        if _is_junk(skill_md):
            continue
        d = skill_md.parent
        name = d.name
        if name in found:
            raise SystemExit(f"duplicate skill name {name!r}: {found[name]} and {d}")
        found[name] = d
    return found


def discover_rules() -> list[tuple[Path, Path, Path]]:
    """(rule file, base dir it is relative to, output subpath). Includes project rules."""
    found = [(p, RULES, p.relative_to(RULES)) for p in sorted(RULES.rglob("*.md")) if p.name != "README.md"]
    project = OUT / PROJECT_RULES_REL
    if project_rules_enabled() and project.is_dir():
        found += [
            (p, project, Path(PROJECT_RULES_DIR) / p.relative_to(project))
            for p in sorted(project.rglob("*.md"))
            if p.name != "README.md"
        ]
    return found


def discover_agents() -> list[Path]:
    if not AGENTS.is_dir():
        return []
    return sorted(p for p in AGENTS.glob("*.md") if p.name != "README.md")


# ---------------------------------------------------------------- rendering


def _yaml_str(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def render_rule(path: Path) -> tuple[str, str]:
    """Return (cursor_mdc, claude_md) text for a canonical rule."""
    meta, body = frontmatter.read(path)
    if not meta:
        raise SystemExit(f"{path}: missing frontmatter (rules need a description plus alwaysApply: true or globs)")
    desc = meta.get("description")
    globs = meta.get("globs") or []
    if isinstance(globs, str):
        globs = [g.strip() for g in globs.split(",") if g.strip()]
    always = bool(meta.get("alwaysApply", False))
    if not desc:
        raise SystemExit(f"{path}: description is required")
    if not always and not globs:
        raise SystemExit(f"{path}: needs alwaysApply: true or at least one glob")
    marker = "<!-- " + MARKER.format(src=display(path)) + " -->\n\n"
    body = body.lstrip("\n")

    cursor = ["---", f"description: {_yaml_str(desc)}"]
    if globs and not always:
        cursor.append(f"globs: {', '.join(globs)}")
    cursor.append(f"alwaysApply: {'true' if always else 'false'}")
    cursor.append("---")
    cursor_text = "\n".join(cursor) + "\n" + marker + body

    if always:
        claude_text = marker + body
    else:
        claude = ["---", "paths:"] + [f"  - {_yaml_str(g)}" for g in globs] + ["---"]
        claude_text = "\n".join(claude) + "\n" + marker + body
    return cursor_text, claude_text


def _yaml_value(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, list):
        v = ", ".join(str(x) for x in v)
    return _yaml_str(str(v))


def render_agent(path: Path) -> dict[str, str]:
    """Return {"claude": text, "cursor": text} for a canonical agent."""
    meta, body = frontmatter.read(path)
    if not meta:
        raise SystemExit(f"{path}: missing frontmatter")
    if meta.get("name") != path.stem:
        raise SystemExit(f"{path}: name must match the file name {path.stem!r}")
    if not meta.get("description"):
        raise SystemExit(f"{path}: description is required")
    marker = "<!-- " + MARKER.format(src=display(path)) + " -->\n\n"
    out = {}
    for tool, keys in AGENT_KEYS.items():
        lines = ["---"] + [f"{k}: {_yaml_value(meta[k])}" for k in keys if k in meta] + ["---"]
        out[tool] = "\n".join(lines) + "\n" + marker + body.lstrip("\n")
    return out


# ---------------------------------------------------------------- planning


def planned_files() -> dict[Path, str]:
    out: dict[Path, str] = {}
    for rule, _base, rel in discover_rules():
        cursor_text, claude_text = render_rule(rule)
        out[OUT / ".cursor" / "rules" / rel.with_suffix(".mdc")] = cursor_text
        out[OUT / ".claude" / "rules" / rel] = claude_text
    for agent in discover_agents():
        rendered = render_agent(agent)
        out[OUT / ".claude" / "agents" / agent.name] = rendered["claude"]
        out[OUT / ".cursor" / "agents" / agent.name] = rendered["cursor"]
    return out


def generated_dirs() -> list[Path]:
    return [OUT / tool / kind for tool in (".claude", ".cursor") for kind in ("rules", "agents")]


def skill_targets(cursor_skills: bool) -> list[Path]:
    targets = [OUT / ".claude" / "skills"]
    if cursor_skills:
        targets.append(OUT / ".cursor" / "skills")
    return targets


def is_generated_file(path: Path) -> bool:
    try:
        return "by scripts/sync.py" in path.read_text(encoding="utf-8")[:4096]
    except (OSError, UnicodeDecodeError):
        return False


def is_managed_skill_entry(entry: Path) -> bool:
    if entry.is_symlink():
        target = (entry.parent / os.readlink(entry)).resolve()
        return SKILLS.resolve() in target.parents
    return entry.is_dir() and (entry / COPY_MARKER).is_file()


# ---------------------------------------------------------------- check


def check(opts: dict) -> list[str]:
    problems: list[str] = []
    for path, text in planned_files().items():
        if not path.is_file():
            problems.append(f"missing {path.relative_to(OUT)}")
        elif path.read_text(encoding="utf-8") != text:
            problems.append(f"stale {path.relative_to(OUT)}")
    planned = set(planned_files())
    for base in generated_dirs():
        if base.is_dir():
            for p in base.rglob("*"):
                if p.is_file() and p not in planned and is_generated_file(p):
                    problems.append(f"orphaned {p.relative_to(OUT)}")
    skills = discover_skills()
    all_targets = skill_targets(True)
    wanted = skill_targets(opts["cursor_skills"])
    for base in all_targets:
        expect = base in wanted
        for name, src in skills.items():
            entry = base / name
            if not expect:
                if is_managed_skill_entry(entry):
                    problems.append(f"unexpected {entry.relative_to(OUT)} (cursor_skills is off)")
                continue
            if opts["copy"]:
                if entry.is_symlink() or not entry.is_dir():
                    problems.append(f"missing copy {entry.relative_to(OUT)}")
                    continue
                cmp = filecmp.dircmp(src, entry, ignore=[COPY_MARKER, "__pycache__"])
                if _dircmp_differs(cmp):
                    problems.append(f"stale copy {entry.relative_to(OUT)}")
            else:
                rel = os.path.relpath(src, base)
                if not entry.is_symlink() or os.readlink(entry) != rel:
                    problems.append(f"missing/wrong symlink {entry.relative_to(OUT)} -> {rel}")
        if base.is_dir():
            for entry in base.iterdir():
                if is_managed_skill_entry(entry) and entry.name not in skills:
                    problems.append(f"orphaned {entry.relative_to(OUT)}")
    return problems


def _dircmp_differs(cmp: filecmp.dircmp) -> bool:
    if cmp.left_only or cmp.right_only or cmp.diff_files or cmp.funny_files:
        return True
    # dircmp compares shallowly by stat; re-check content of common files.
    _, mismatch, errors = filecmp.cmpfiles(cmp.left, cmp.right, cmp.common_files, shallow=False)
    if mismatch or errors:
        return True
    return any(_dircmp_differs(sub) for sub in cmp.subdirs.values())


# ---------------------------------------------------------------- write


def write(opts: dict) -> None:
    planned = planned_files()
    for base in generated_dirs():
        if base.is_dir():
            for p in list(base.rglob("*")):
                if p.is_file() and p not in planned and is_generated_file(p):
                    p.unlink()
            for d in sorted((p for p in base.rglob("*") if p.is_dir()), reverse=True):
                if not any(d.iterdir()):
                    d.rmdir()  # a dropped profile leaves empty folders behind
    for path, text in planned.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    skills = discover_skills()
    wanted = skill_targets(opts["cursor_skills"])
    for base in skill_targets(True):
        # Rebuild from scratch: drop every entry this script manages, keep anything else.
        if base.is_dir():
            for entry in list(base.iterdir()):
                if is_managed_skill_entry(entry):
                    _remove(entry)
        if base not in wanted:
            if base.is_dir() and not any(base.iterdir()):
                base.rmdir()
            continue
        base.mkdir(parents=True, exist_ok=True)
        for name, src in skills.items():
            entry = base / name
            if entry.exists() or entry.is_symlink():
                raise SystemExit(f"{entry} exists and is not managed by sync.py; move it into skills/ first")
            if opts["copy"]:
                shutil.copytree(src, entry, ignore=shutil.ignore_patterns(*IGNORE_NAMES))
                (entry / COPY_MARKER).write_text(display(src) + "\n", encoding="utf-8")
            else:
                entry.symlink_to(os.path.relpath(src, base), target_is_directory=True)

    # Merge, don't overwrite: an installed kit keeps its profiles / file hashes in this file.
    state = _read_state()
    state.update({"copy": opts["copy"], "cursor_skills": opts["cursor_skills"]})
    STATE_FILE.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def _remove(entry: Path) -> None:
    if entry.is_symlink():
        entry.unlink()
    else:
        shutil.rmtree(entry)


# ---------------------------------------------------------------- main


def _read_state() -> dict:
    return json.loads(STATE_FILE.read_text(encoding="utf-8")) if STATE_FILE.is_file() else {}


def load_opts(args: argparse.Namespace) -> dict:
    saved = {"copy": False, "cursor_skills": False}
    state = _read_state()
    for key in saved:
        if key in state:
            saved[key] = bool(state[key])
    if args.copy:
        saved["copy"] = True
    if args.symlink:
        saved["copy"] = False
    if args.cursor_skills:
        saved["cursor_skills"] = True
    if args.no_cursor_skills:
        saved["cursor_skills"] = False
    return saved


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--copy", action="store_true", help="copy skills instead of symlinking")
    mode.add_argument("--symlink", action="store_true", help="symlink skills (default)")
    cur = p.add_mutually_exclusive_group()
    cur.add_argument("--cursor-skills", action="store_true", help="also populate .cursor/skills/")
    cur.add_argument("--no-cursor-skills", action="store_true", help="don't populate .cursor/skills/ (default)")
    p.add_argument("--check", action="store_true", help="verify only; exit 1 on drift")
    p.add_argument("--source", type=Path, default=ROOT, help="where skills/, rules/, agents/ live (default: repo root)")
    p.add_argument("--out", type=Path, default=ROOT, help="where .claude/ and .cursor/ are written (default: repo root)")
    args = p.parse_args()
    configure(args.source, args.out)
    opts = load_opts(args)

    if args.check:
        problems = check(opts)
        if problems:
            print("adapters out of sync (re-run sync.py with the same options):")
            for prob in problems:
                print("  -", prob)
            return 1
        print("adapters in sync")
        return 0

    write(opts)
    n_skills = len(discover_skills())
    n_rules = len(discover_rules())
    n_agents = len(discover_agents())
    where = ".claude/skills" + (" + .cursor/skills" if opts["cursor_skills"] else "")
    how = "copies" if opts["copy"] else "symlinks"
    print(
        f"synced {n_skills} skills ({how} in {where}), {n_rules} rules (.cursor/rules, .claude/rules)"
        f" and {n_agents} agents (.cursor/agents, .claude/agents)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
