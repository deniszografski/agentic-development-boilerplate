#!/usr/bin/env python3
"""Install, update and inspect the agent kit in a project (local checkout, no network).

    python3 scripts/install.py install <target> --profiles angular-web,ionic [--dry-run] [--force]
    python3 scripts/install.py update  <target> [--profiles ...] [--dry-run] [--force]
    (install / update also take --stop-hook / --no-stop-hook: opt in to the Stop hook)
    python3 scripts/install.py status  <target>

Profiles come from profiles.json (`shared` is always installed; `ionic` pulls in
`angular-web`). `--profiles` always names the complete set, so re-running with a
different list adds or removes profiles using the same rules as an update.

What lives where in the target project
  Managed (this script owns it; hashes are recorded in <target>/.agent-sync.json):
    .agent-kit/**            skills, rules, agents, style guides, hooks, templates/sdlc, scripts, SOURCES.md, README.md
    managed blocks           between agent-kit:begin / agent-kit:end markers in
                             AGENTS.md, CLAUDE.md and .gitignore
  Generated (by .agent-kit/scripts/sync.py, run at the end):
    .claude/**, .cursor/**   commit these too; never edit by hand
  Merged:
    .claude/settings.json    permissions are unioned, other keys are kept; the kit's hooks
                             (commands under .agent-kit/hooks/) are added or refreshed in place
  Seeded (written only if missing):
    REVIEW.md, docs/agents/notes.md, and the "Project commands" stub of a new AGENTS.md
  Project-owned (never touched):
    the rest of AGENTS.md / CLAUDE.md / .gitignore, docs/agents/** (incl.
    docs/agents/rules/), docs/sdlc/**, everything else

Update rules for a managed item (disk = file now, rec = recorded hash, new = upstream)
    disk == rec           -> overwritten when upstream changed
    disk != rec, new == rec  -> local edit kept
    disk != rec, new != rec  -> conflict: upstream version written to <file>.new, local kept
    removed upstream / profile dropped -> deleted only if never edited locally
    existing file with no record -> refused unless identical or --force

Exit status: 0 ok, 1 error or refusal, 2 finished with conflicts.
Python 3.9+, standard library only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True

KIT = Path(__file__).resolve().parent.parent
KIT_DIR = ".agent-kit"
LOCK = ".agent-sync.json"
ALWAYS = "shared"
STYLE_GUIDE_PREFIX = ("`style-guide/", "`.agent-kit/style-guide/")

MD_BEGIN = re.compile(r"<!-- agent-kit:begin\b[^>]*-->")
MD_END = "<!-- agent-kit:end -->"
GI_BEGIN = re.compile(r"# agent-kit:begin\b[^\n]*")
GI_END = "# agent-kit:end"
BLOCKS = {  # file -> (begin regex, end marker)
    "AGENTS.md": (MD_BEGIN, MD_END),
    "CLAUDE.md": (MD_BEGIN, MD_END),
    ".gitignore": (GI_BEGIN, GI_END),
}

GITIGNORE_BLOCK = """# agent-kit:begin - managed by the agent kit; edits here are overwritten on update
# Personal agent settings (team settings in .claude/settings.json are committed)
.claude/settings.local.json
CLAUDE.local.md

# Secrets - never commit
.env
.env.*
!.env.example
*.jks
*.keystore
*.p12
*.p8
*.mobileprovision
# agent-kit:end"""

PROJECT_COMMANDS_STUB = """## Project commands

<!-- Project-owned: kit updates never touch anything outside the agent-kit block above. -->

- Build: `TODO`
- Lint: `TODO`
- Type check: `TODO`
- Test: `TODO`
"""

KIT_README = """# Agent kit (managed)

Installed and updated by the agentic-development-boilerplate (`scripts/install.py`).
Do not edit files here. A local edit is kept on update, but if the same file
also changed upstream the update writes `<file>.new` next to it and reports a conflict.

- `skills/`, `rules/`, `agents/`, `style-guide/`: kit content for the installed
  profiles (see `profiles` in `../.agent-sync.json`).
- `scripts/sync.py`: regenerates `.claude/` and `.cursor/` from this folder and
  from `docs/agents/rules/`. Run `python3 .agent-kit/scripts/sync.py --source .agent-kit --out .`
- `scripts/validate.py`: `python3 .agent-kit/scripts/validate.py --target .`
- `SOURCES.md`, `references/`: attribution and the books the book-skills depend on.

Project-owned (never touched by updates): the project section of `AGENTS.md`,
`docs/agents/` (notes and `rules/`), `docs/sdlc/`.

Update from a checkout of the boilerplate:
`python3 scripts/install.py update <this project>`.
"""

HOOK_MARK = ".agent-kit/hooks/"
HOOK_GROUPS = [  # (event, matcher, script, opt-in)
    ("PreToolUse", "Bash", "guard_bash.py", False),
    ("PreToolUse", "Edit|Write|MultiEdit|NotebookEdit", "guard_paths.py", False),
    ("Stop", "", "stop_checks.py", True),
]

KIT_ALLOW = [
    "Bash(python3 .agent-kit/scripts/validate.py --target .)",
    "Bash(python3 .agent-kit/scripts/sync.py --source .agent-kit --out . --check)",
]


class Error(Exception):
    pass


def check_project_rules(target: Path) -> None:
    """Fail early (before anything is written) if a project rule can't be rendered."""
    sys.path.insert(0, str(KIT / "scripts"))
    import frontmatter

    folder = target / "docs" / "agents" / "rules"
    bad = []
    for f in sorted(folder.rglob("*.md")) if folder.is_dir() else []:
        if f.name == "README.md":
            continue
        try:
            meta, _ = frontmatter.read(f)
        except (frontmatter.FrontmatterError, UnicodeDecodeError) as e:
            bad.append(f"{f.relative_to(target).as_posix()}: unreadable frontmatter ({e})")
            continue
        globs = (meta or {}).get("globs")
        if not meta or not meta.get("description") or not (meta.get("alwaysApply") or globs):
            bad.append(f"{f.relative_to(target).as_posix()}: needs frontmatter with a description and either alwaysApply: true or globs")
    if bad:
        raise Error("project rules in docs/agents/rules/ must have frontmatter (description plus alwaysApply: true or globs):\n  " + "\n  ".join(bad))


# ---------------------------------------------------------------- helpers


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def is_junk(path: Path) -> bool:
    return "__pycache__" in path.parts or path.suffix == ".pyc" or path.name == ".DS_Store"


def read_bytes(p: Path):
    try:
        return p.read_bytes()
    except FileNotFoundError:
        return None


def read_text(p: Path):
    data = read_bytes(p)
    return None if data is None else data.decode("utf-8")


# ---------------------------------------------------------------- manifest


def load_manifest(kit: Path) -> dict:
    return json.loads((kit / "profiles.json").read_text(encoding="utf-8"))["profiles"]


def resolve_profiles(manifest: dict, requested) -> list:
    wanted = set(requested) | {ALWAYS}
    unknown = sorted(wanted - set(manifest))
    if unknown:
        raise Error(f"unknown profile(s): {', '.join(unknown)} (known: {', '.join(manifest)})")
    changed = True
    while changed:
        changed = False
        for name in list(wanted):
            for req in manifest[name].get("requires", []):
                if req not in wanted:
                    wanted.add(req)
                    changed = True
    return [n for n in manifest if n in wanted]  # manifest order


def profile_sources(kit: Path, profile: dict) -> dict:
    """kit-relative posix path -> source Path, for everything the profile ships."""
    out = {}
    for pattern in profile.get("skills", []):
        for d in sorted(kit.glob(pattern)):
            if (d / "SKILL.md").is_file():
                for f in sorted(d.rglob("*")):
                    if f.is_file() and not is_junk(f):
                        out[f.relative_to(kit).as_posix()] = f
    for key in ("rules", "style_guides", "agents", "templates", "hooks"):
        for pattern in profile.get(key, []):
            for f in sorted(kit.glob(pattern)):
                if f.is_file() and f.name != "README.md" and not is_junk(f):
                    out[f.relative_to(kit).as_posix()] = f
    return out


# ---------------------------------------------------------------- content


def rewrite_text(text: str) -> str:
    return text.replace(*STYLE_GUIDE_PREFIX)


def filter_tables(text: str, installed: set, headers=("Load", "Skill")) -> str:
    """Drop table rows whose skills are all uninstalled; fail on rows that mix both."""
    lines = text.split("\n")
    out = []
    col = None
    for line in lines:
        if not line.startswith("|"):
            col = None
            out.append(line)
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if col is None:  # header row of a table
            col = next((i for i, c in enumerate(cells) if c in headers), -1)
            out.append(line)
            continue
        if col < 0 or col >= len(cells) or set(line) <= set("|-: "):
            out.append(line)
            continue
        names = re.findall(r"`([a-z0-9]+(?:-[a-z0-9]+)+)`", cells[col])
        present = [n for n in names if n in installed]
        if names and not present:
            continue
        if names and len(present) != len(names):
            missing = sorted(set(names) - installed)
            raise Error(f"table row mixes installed and uninstalled skills ({', '.join(missing)}): {line[:80]}")
        out.append(line)
    return "\n".join(out)


def find_block(text: str, file: str):
    begin, end = BLOCKS[file]
    m = begin.search(text)
    if not m:
        return None
    e = text.find(end, m.end())
    if e == -1:
        return None
    return m.start(), e + len(end)


def extract_block(text: str, file: str) -> str:
    span = find_block(text, file)
    if not span:
        raise Error(f"{file} in the boilerplate has no agent-kit:begin / agent-kit:end markers")
    return text[span[0] : span[1]]


def put_block(text, file: str, block: str, stub: str = "") -> str:
    """Return `text` with the managed block inserted or replaced."""
    if text is None or not text.strip():
        return block + "\n" + (("\n" + stub) if stub else "")
    span = find_block(text, file)
    if span:
        return text[: span[0]] + block + text[span[1] :]
    return text.rstrip("\n") + "\n\n" + block + "\n"


def build_desired(kit: Path, manifest: dict, profiles: list):
    """Return (files, blocks, skills): files = {target path: (bytes, source|None)}."""
    sources = {}
    for name in profiles:
        sources.update(profile_sources(kit, manifest[name]))
    skills = {Path(rel).parent.name for rel in sources if rel.endswith("/SKILL.md")}

    files = {}
    for rel, src in sources.items():
        data = src.read_bytes()
        if src.suffix == ".md":
            data = rewrite_text(data.decode("utf-8")).encode("utf-8")
        files[f"{KIT_DIR}/{rel}"] = (data, src)
    for rel in ("scripts/sync.py", "scripts/frontmatter.py", "scripts/validate.py", "SOURCES.md"):
        files[f"{KIT_DIR}/{rel}"] = ((kit / rel).read_bytes(), kit / rel)
    index = (kit / "references/books/INDEX.md").read_text(encoding="utf-8")
    files[f"{KIT_DIR}/references/books/INDEX.md"] = (rewrite_text(filter_tables(index, skills)).encode("utf-8"), None)
    files[f"{KIT_DIR}/README.md"] = (KIT_README.encode("utf-8"), None)

    agents_block = extract_block((kit / "AGENTS.md").read_text(encoding="utf-8"), "AGENTS.md")
    blocks = {
        "AGENTS.md": rewrite_text(filter_tables(agents_block, skills)),
        "CLAUDE.md": extract_block((kit / "CLAUDE.md").read_text(encoding="utf-8"), "CLAUDE.md"),
        ".gitignore": GITIGNORE_BLOCK,
    }
    return files, blocks, skills


# ---------------------------------------------------------------- planning


def classify(disk, rec, new, force: bool) -> str:
    """Decide what to do with one managed item (hashes or None)."""
    if disk is None:
        return "restore" if rec else "create"
    if rec is None:
        if disk == new:
            return "adopt"
        return "overwrite" if force else "refuse"
    if disk == rec:
        return "unchanged" if rec == new else "update"
    if disk == new:
        return "converged"
    if new == rec:
        return "keep-local"
    return "overwrite" if force else "conflict"


def plan(target: Path, lock_files: dict, files: dict, blocks: dict, force: bool) -> list:
    """List of entries {key, kind, action, ...}; reads the target, writes nothing."""
    entries = []
    for key in sorted(files):
        data, _src = files[key]
        disk = read_bytes(target / key)
        action = classify(sha(disk) if disk is not None else None, lock_files.get(key), sha(data), force)
        entries.append({"key": key, "kind": "file", "action": action, "new": sha(data)})
    for file in sorted(blocks):
        key = f"{file}#agent-kit"
        text = read_text(target / file)
        span = find_block(text, file) if text is not None else None
        disk = sha(text[span[0] : span[1]].encode("utf-8")) if span else None
        new = sha(blocks[file].encode("utf-8"))
        entries.append({"key": key, "kind": "block", "file": file, "action": classify(disk, lock_files.get(key), new, force), "new": new})
    wanted = {e["key"] for e in entries}
    for key, rec in sorted(lock_files.items()):
        if key in wanted:
            continue
        disk = read_bytes(target / key)
        if disk is None:
            action = "forget"
        elif sha(disk) == rec:
            action = "remove"
        else:
            action = "release"  # edited locally: keep the file, stop managing it
        entries.append({"key": key, "kind": "file", "action": action, "new": None})
    return entries


# ---------------------------------------------------------------- applying


def write_file(path: Path, data: bytes, src) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    if src is not None:
        shutil.copymode(src, path)


def prune_empty_dirs(target: Path, path: Path) -> None:
    stop = target / KIT_DIR
    d = path.parent
    while d != stop and stop in d.parents and d.is_dir() and not any(d.iterdir()):
        d.rmdir()
        d = d.parent


def apply_plan(target: Path, entries: list, files: dict, blocks: dict, lock_files: dict) -> dict:
    """Perform the writes; return the new `files` record."""
    record = dict(lock_files)
    for e in entries:
        key, action = e["key"], e["action"]
        if e["kind"] == "file" and e["new"] is not None:
            path = target / key
            data, src = files[key]
            if action in ("create", "restore", "update", "overwrite"):
                write_file(path, data, src)
                record[key] = e["new"]
            elif action in ("adopt", "converged"):
                record[key] = e["new"]
            elif action == "conflict":
                write_file(Path(str(path) + ".new"), data, src)
            if action != "conflict" and Path(str(path) + ".new").exists():
                Path(str(path) + ".new").unlink()
        elif e["kind"] == "block":
            file = e["file"]
            path = target / file
            current = read_text(path)
            stub = PROJECT_COMMANDS_STUB if file == "AGENTS.md" else ""
            proposed = put_block(current, file, blocks[file], stub)
            if action in ("create", "restore", "update", "overwrite"):
                path.write_text(proposed, encoding="utf-8")
                record[key] = e["new"]
            elif action in ("adopt", "converged"):
                record[key] = e["new"]
            elif action == "conflict":
                Path(str(path) + ".new").write_text(proposed, encoding="utf-8")
            if action != "conflict" and Path(str(path) + ".new").exists():
                Path(str(path) + ".new").unlink()
        else:  # removed upstream or profile dropped
            if action == "remove":
                (target / key).unlink()
                prune_empty_dirs(target, target / key)
            record.pop(key, None)
    return record


def merge_settings(target: Path, kit: Path, dry_run: bool, stop_hook: bool = False) -> str:
    """Merge the kit's permissions into .claude/settings.json. Returns what happened."""
    path = target / ".claude" / "settings.json"
    base = json.loads((kit / ".claude" / "settings.json").read_text(encoding="utf-8"))
    kit_perm = {"allow": list(KIT_ALLOW), "deny": list(base.get("permissions", {}).get("deny", []))}
    existed = path.is_file()
    try:
        data = json.loads(path.read_text(encoding="utf-8")) if existed else {}
    except json.JSONDecodeError as e:
        raise Error(f"{path} is not valid JSON ({e}); fix it or move it away") from e
    if not isinstance(data, dict):
        raise Error(f"{path} must contain a JSON object")
    before = json.dumps(data, sort_keys=True)
    if "$schema" not in data:
        data = {"$schema": base.get("$schema", "https://json.schemastore.org/claude-code-settings.json"), **data}
    perms = data.setdefault("permissions", {})
    for kind, wanted in kit_perm.items():
        cur = perms.setdefault(kind, [])
        cur.extend(x for x in wanted if x not in cur)
    merge_hooks(data, stop_hook)
    if json.dumps(data, sort_keys=True) == before:
        return "unchanged"
    if not dry_run:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return "merged" if existed else "created"


def kit_hook_command(script: str) -> str:
    return f'python3 "${{CLAUDE_PROJECT_DIR}}/{HOOK_MARK}{script}"'


def merge_hooks(data: dict, stop_hook: bool) -> None:
    """Add or refresh the kit's hooks in settings data, leaving other hooks alone.

    Kit hooks are recognized by their command containing `.agent-kit/hooks/`. Existing
    kit entries that are still wanted stay where they are; unwanted ones (for example
    the Stop hook after --no-stop-hook) are removed; missing ones are appended.
    """
    wanted = {(ev, m, kit_hook_command(script)) for ev, m, script, opt in HOOK_GROUPS if stop_hook or not opt}
    had_hooks = "hooks" in data
    hooks = data.setdefault("hooks", {})
    placed = set()
    emptied = set()
    for event in list(hooks):
        groups = hooks[event]
        if not isinstance(groups, list):
            continue
        for group in groups:
            kept = []
            for h in group.get("hooks", []):
                cmd = h.get("command", "") if isinstance(h, dict) else ""
                if HOOK_MARK in cmd:
                    key = (event, group.get("matcher", ""), cmd)
                    if key in wanted and key not in placed:
                        placed.add(key)
                        kept.append(h)
                    continue
                kept.append(h)
            group["hooks"] = kept
        kept_groups = [g for g in groups if g.get("hooks")]
        if kept_groups or not groups:
            hooks[event] = kept_groups if groups else groups
        else:
            emptied.add(event)  # only kit hooks were in it
            hooks[event] = []
    for ev, matcher, script, opt in HOOK_GROUPS:
        key = (ev, matcher, kit_hook_command(script))
        if key in wanted and key not in placed:
            group = {"hooks": [{"type": "command", "command": key[2]}]}
            if matcher:
                group = {"matcher": matcher, **group}
            hooks.setdefault(ev, []).append(group)
    for event in emptied:
        if hooks.get(event) == []:
            del hooks[event]
    if not hooks and "hooks" in data and not had_hooks:
        del data["hooks"]


def seed_sources(kit: Path, profiles: list) -> dict:
    """Seed files (target path -> template path in the kit) of the installed profiles."""
    out = {}
    manifest = load_manifest(kit)
    for name in profiles:
        for dest, src in manifest[name].get("seeds", {}).items():
            out[dest] = kit / src
    return out


def seed(target: Path, kit: Path, profiles: list, dry_run: bool) -> list:
    """Write seed files that do not exist yet; never touch existing ones."""
    done = []
    for dest, src in sorted(seed_sources(kit, profiles).items()):
        path = target / dest
        if path.exists():
            continue
        if not dry_run:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
        done.append(dest)
    return done


def git_info(kit: Path) -> dict:
    try:
        commit = subprocess.run(["git", "-C", str(kit), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
        dirty = bool(subprocess.run(["git", "-C", str(kit), "status", "--porcelain"], capture_output=True, text=True, check=True).stdout.strip())
    except (OSError, subprocess.CalledProcessError):
        return {}
    return {"commit": commit, "dirty": dirty}


def read_lock(target: Path) -> dict:
    p = target / LOCK
    if not p.is_file():
        return {}
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise Error(f"{p} is not valid JSON ({e})") from e


def run_sync(target: Path, lock: dict) -> None:
    mode = "--copy" if lock.get("copy", True) else "--symlink"
    cmd = [sys.executable, str(target / KIT_DIR / "scripts" / "sync.py"), "--source", KIT_DIR, "--out", ".", mode]
    r = subprocess.run(cmd, cwd=target, capture_output=True, text=True)
    if r.returncode != 0:
        raise Error("sync.py failed:\n" + (r.stdout + r.stderr).strip())
    print(r.stdout.strip())


def write_lock(target: Path, kit: Path, profiles: list, record: dict, old: dict, stop_hook: bool) -> None:
    lock = read_lock(target)  # sync.py has just merged copy / cursor_skills into it
    version = (kit / "VERSION").read_text(encoding="utf-8").strip()
    new = {
        "copy": lock.get("copy", True),
        "cursor_skills": lock.get("cursor_skills", False),
        "kit": {"version": version, **git_info(kit)},
        "profiles": profiles,
        "options": {"stop_hook": stop_hook},
        "files": dict(sorted(record.items())),
    }
    for k, v in lock.items():  # keep keys we don't own
        new.setdefault(k, v)
    (target / LOCK).write_text(json.dumps(new, indent=2) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- commands


def summarize(entries: list, quiet_unchanged: bool = True) -> list:
    counts = {}
    for e in entries:
        counts[e["action"]] = counts.get(e["action"], 0) + 1
    lines = []
    quiet = {"unchanged"} if quiet_unchanged else set()
    if counts.get("create", 0) > 25:
        quiet.add("create")  # a fresh install lists hundreds of files; the count line says enough
    for e in entries:
        if e["action"] in quiet:
            continue
        lines.append(f"  {e['action']:<10} {e['key']}")
    lines.append("  " + ", ".join(f"{n} {a}" for a, n in sorted(counts.items())))
    return lines


def command_apply(args, creating: bool) -> int:
    target = Path(args.target).resolve()
    if not target.is_dir():
        raise Error(f"{target} is not a directory")
    if target == KIT:
        raise Error("target is the boilerplate itself")
    manifest = load_manifest(KIT)
    old = read_lock(target)
    if args.profiles:
        requested = [p.strip() for p in args.profiles.split(",") if p.strip()]
    elif not creating and old.get("profiles"):
        requested = old["profiles"]
    else:
        raise Error("--profiles is required (e.g. --profiles angular-web,ionic)" if creating else f"no kit installed in {target}: run install first")
    profiles = resolve_profiles(manifest, requested)
    check_project_rules(target)
    files, blocks, _skills = build_desired(KIT, manifest, profiles)
    lock_files = old.get("files", {})
    if args.stop_hook:
        stop_hook = True
    elif args.no_stop_hook:
        stop_hook = False
    else:
        stop_hook = bool(old.get("options", {}).get("stop_hook", False))
    entries = plan(target, lock_files, files, blocks, args.force)

    refused = [e["key"] for e in entries if e["action"] == "refuse"]
    if refused:
        print("refusing to overwrite existing files that the kit did not install (use --force to replace them):")
        for k in refused:
            print("  " + k)
        return 1
    conflicts = [e["key"] for e in entries if e["action"] == "conflict"]
    print(f"profiles: {', '.join(profiles)}")
    for line in summarize(entries):
        print(line)

    if args.dry_run:
        print(f"settings: {merge_settings(target, KIT, True, stop_hook)} (.claude/settings.json)")
        for s in seed(target, KIT, profiles, True):
            print(f"  would seed {s}")
        print("dry run: nothing was written")
        return 2 if conflicts else 0

    record = apply_plan(target, entries, files, blocks, lock_files)
    print(f"settings: {merge_settings(target, KIT, False, stop_hook)} (.claude/settings.json)")
    for s in seed(target, KIT, profiles, False):
        print(f"  seeded {s}")
    run_sync(target, old)
    write_lock(target, KIT, profiles, record, old, stop_hook)
    for e in entries:
        if e["action"] == "release":
            print(f"note: {e['key']} was edited locally and is no longer shipped; it is now project-owned")
    for k in conflicts:
        print(f"CONFLICT {k}: edited locally and changed upstream; upstream version written to {k.split('#')[0]}.new")
    return 2 if conflicts else 0


def command_status(args) -> int:
    target = Path(args.target).resolve()
    old = read_lock(target)
    if not old.get("kit"):
        raise Error(f"no kit installed in {target}")
    manifest = load_manifest(KIT)
    profiles = resolve_profiles(manifest, old.get("profiles", []))
    files, blocks, _ = build_desired(KIT, manifest, profiles)
    entries = plan(target, old.get("files", {}), files, blocks, False)
    upstream = (KIT / "VERSION").read_text(encoding="utf-8").strip()
    kit = old["kit"]
    print(f"installed kit {kit.get('version')}" + (f" @ {kit['commit'][:10]}{' (dirty)' if kit.get('dirty') else ''}" if kit.get("commit") else ""))
    print(f"this checkout: {upstream}")
    print(f"profiles: {', '.join(old.get('profiles', []))}")
    labels = {
        "update": "update available",
        "keep-local": "edited locally (upstream unchanged)",
        "conflict": "edited locally AND changed upstream",
        "restore": "missing (update will restore)",
        "remove": "removed upstream",
        "release": "removed upstream, edited locally",
    }
    shown = 0
    for e in entries:
        if e["action"] in labels:
            print(f"  {labels[e['action']]:<40} {e['key']}")
            shown += 1
    pending = sorted(p.relative_to(target).as_posix() for p in (target / KIT_DIR).rglob("*.new")) if (target / KIT_DIR).is_dir() else []
    pending += [f"{f}.new" for f in BLOCKS if (target / f"{f}.new").exists()]
    for p in pending:
        print(f"  unresolved conflict file                 {p}")
    if not shown and not pending:
        print("up to date")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("install", "update"):
        s = sub.add_parser(name)
        s.add_argument("target")
        s.add_argument("--profiles", help="comma-separated; required for install")
        s.add_argument("--dry-run", action="store_true")
        s.add_argument("--force", action="store_true", help="overwrite unrecorded files and conflicting edits")
        s.add_argument("--stop-hook", action="store_true", help="enable the opt-in Stop hook (recorded in options.stop_hook)")
        s.add_argument("--no-stop-hook", action="store_true", help="disable the Stop hook again")
    s = sub.add_parser("status")
    s.add_argument("target")
    s.add_argument("--dry-run", action="store_true", help="accepted for symmetry; status never writes")
    args = p.parse_args()
    try:
        if args.cmd == "status":
            return command_status(args)
        return command_apply(args, creating=args.cmd == "install")
    except Error as e:
        print(f"error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
