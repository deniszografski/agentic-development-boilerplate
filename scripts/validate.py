#!/usr/bin/env python3
"""Validate the boilerplate (default) or a project that has the kit installed (--target).

Boilerplate checks
  1. Every skills/**/SKILL.md has frontmatter with `name` and `description`;
     `name` matches its folder, is lowercase-hyphenated, <= 64 chars; names are
     unique; no skill is nested inside another skill.
  2. Descriptions fit the Agent Skills limit (1024 chars) - warning only, since
     vendored upstream text is kept verbatim.
  3. Vendored skills (those with SOURCE.md) ship a LICENSE / LICENSE.txt.
  4. Every relative Markdown link in tracked docs resolves to an existing file.
  5. Every rule has a description and either alwaysApply: true or globs.
  6. Out-of-scope stacks (React Native, Expo, Flutter, Ionic React/Vue) have no skills.
  7. Every skill named in AGENTS.md's routing table exists.
  8. Every agents/<name>.md has a description and `name` equal to its file name.
  9. .claude/ and .cursor/ adapters match the canonical tree (scripts/sync.py --check).
 10. profiles.json assigns every skill, rule, style guide and agent to exactly one
     profile, and every pattern and `requires` entry resolves.
 11. Always-on context (kit block of AGENTS.md + CLAUDE.md + alwaysApply rules)
     stays within 8,000 characters. Per-profile skill description totals only warn.
 12. The original skills (no SOURCE.md) keep descriptions <= 400 characters.
 13. scripts/, tests/ and hooks/ parse as Python 3.9 (syntax only; library APIs are not checked).

Target mode (python3 .agent-kit/scripts/validate.py --target .)
  Checks the lock file against disk (missing files fail, local edits and pending
  `.new` conflict files warn), that adapters are in sync, that the routing table
  names only installed skills, links inside .agent-kit, that every referenced
  style-guide file exists, skill / rule / agent frontmatter, and the always-on
  budget (kit part fails above 8,000 characters; kit plus project content only
  warns above 12,000). Boilerplate-only checks (manifest, vendoring, scope) are skipped.

Exit status 1 on any error. Usage: python3 scripts/validate.py [--target DIR]
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import frontmatter  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent  # project root (boilerplate or target)
BASE = ROOT  # where skills/, rules/, agents/, style-guide/ live (ROOT/.agent-kit in a target)
TARGET_MODE = False
KIT_DIR = ".agent-kit"
ALWAYS_ON_LIMIT = 8000  # kit part of the always-on context: fail above this
ALWAYS_ON_TOTAL_WARN = 12000  # kit + project content in a target: warn above this
ORIGINAL_DESC_LIMIT = 400
PROFILE_DESC_WARN = 5000  # per profile, sum of skill description characters
INSTALLED_DESC_WARN = 9000
BEGIN_RE = re.compile(r"<!-- agent-kit:begin\b[^>]*-->")
END_MARK = "<!-- agent-kit:end -->"
GI_BEGIN_RE = re.compile(r"# agent-kit:begin\b[^\n]*")
GI_END_MARK = "# agent-kit:end"
STYLE_REF_RE = re.compile(r"(?:\.agent-kit/)?style-guide/([A-Za-z0-9_.-]+\.md)")
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
OUT_OF_SCOPE = re.compile(r"(react-native|expo|flutter|ionic-react|ionic-vue|capacitor-react|capacitor-vue)")
DOC_ROOTS = ["skills", "style-guide", "rules", "agents", "references", "workflows", "templates"]
ROOT_DOCS = ["README.md", "AGENTS.md", "CLAUDE.md", "SOURCES.md"]

errors: list[str] = []
warnings: list[str] = []


def rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix()


def find_kit_block(text: str, file: str = "AGENTS.md"):
    """The managed block of a file, or None when the markers are missing."""
    begin, end = (GI_BEGIN_RE, GI_END_MARK) if file == ".gitignore" else (BEGIN_RE, END_MARK)
    m = begin.search(text)
    if m:
        e = text.find(end, m.end())
        if e != -1:
            return text[m.start() : e + len(end)]
    return None


def kit_block(text: str, file: str = "AGENTS.md") -> str:
    """The managed part of AGENTS.md / CLAUDE.md (the whole text if there are no markers)."""
    block = find_kit_block(text, file)
    return text if block is None else block


def check_skills() -> None:
    seen: dict[str, Path] = {}
    skill_dirs = sorted(p.parent for p in (BASE / "skills").rglob("SKILL.md"))
    for d in skill_dirs:
        for other in skill_dirs:
            if other != d and other in d.parents:
                errors.append(f"{rel(d)}: skill nested inside skill {rel(other)}")
        try:
            meta, _ = frontmatter.read(d / "SKILL.md")
        except frontmatter.FrontmatterError as e:
            errors.append(f"{rel(d)}/SKILL.md: bad frontmatter: {e}")
            continue
        if not meta:
            errors.append(f"{rel(d)}/SKILL.md: no frontmatter")
            continue
        name, desc = meta.get("name"), meta.get("description")
        if not isinstance(name, str) or not name:
            errors.append(f"{rel(d)}/SKILL.md: missing name")
            continue
        if name != d.name:
            errors.append(f"{rel(d)}/SKILL.md: name {name!r} != folder {d.name!r}")
        if not NAME_RE.match(name) or len(name) > 64:
            errors.append(f"{rel(d)}/SKILL.md: invalid name {name!r}")
        if name in seen:
            errors.append(f"duplicate skill name {name!r}: {rel(seen[name])} and {rel(d)}")
        seen[name] = d
        if not isinstance(desc, str) or not desc.strip():
            errors.append(f"{rel(d)}/SKILL.md: missing description")
        elif len(desc) > 1024:
            warnings.append(f"{rel(d)}/SKILL.md: description is {len(desc)} chars (> 1024)")
        if (d / "SOURCE.md").is_file() and not any((d / f).is_file() for f in ("LICENSE", "LICENSE.txt", "LICENSE.md")):
            errors.append(f"{rel(d)}: vendored skill without LICENSE")
        if OUT_OF_SCOPE.search(name):
            errors.append(f"{rel(d)}: out-of-scope stack skill {name!r}")
    print(f"skills: {len(seen)} checked")


def iter_docs():
    if TARGET_MODE:  # only the kit's own docs; project-owned docs are the project's business
        yield from sorted(p for p in BASE.rglob("*.md") if "__pycache__" not in p.parts)
        return
    for f in ROOT_DOCS:
        p = ROOT / f
        if p.is_file():
            yield p
    for root in DOC_ROOTS:
        base = ROOT / root
        if base.is_dir():
            yield from sorted(base.rglob("*.md"))


def check_links() -> None:
    count = 0
    for doc in iter_docs():
        in_fence = False
        for lineno, line in enumerate(doc.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if FENCE_RE.match(line):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            # drop inline code spans so `[x](y)` examples are ignored
            line = re.sub(r"`[^`]*`", "", line)
            for m in LINK_RE.finditer(line):
                target = m.group(1)
                if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target) or target.startswith("#"):
                    continue
                path_part = target.split("#", 1)[0].split("?", 1)[0]
                if not path_part:
                    continue
                count += 1
                resolved = (doc.parent / path_part).resolve()
                if not resolved.exists():
                    errors.append(f"{rel(doc)}:{lineno}: broken link -> {target}")
    print(f"links: {count} relative links checked")


def check_rules() -> None:
    rules = [p for p in (BASE / "rules").rglob("*.md") if p.name != "README.md"]
    if TARGET_MODE and (ROOT / "docs" / "agents" / "rules").is_dir():
        rules += [p for p in (ROOT / "docs" / "agents" / "rules").rglob("*.md") if p.name != "README.md"]
    for r in rules:
        try:
            meta, body = frontmatter.read(r)
        except frontmatter.FrontmatterError as e:
            errors.append(f"{rel(r)}: bad frontmatter: {e}")
            continue
        if not meta or not meta.get("description"):
            errors.append(f"{rel(r)}: missing description")
            continue
        globs = meta.get("globs") or []
        if not meta.get("alwaysApply") and not globs:
            errors.append(f"{rel(r)}: needs alwaysApply: true or globs")
        if any("{" in g for g in (globs if isinstance(globs, list) else [globs])):
            warnings.append(f"{rel(r)}: brace expansion in globs is not portable")
        if len(body.splitlines()) > 60:
            warnings.append(f"{rel(r)}: {len(body.splitlines())} lines; rules should stay thin")
    print(f"rules: {len(rules)} checked")


def check_agents() -> None:
    agents = [p for p in (BASE / "agents").glob("*.md") if p.name != "README.md"]
    for a in agents:
        try:
            meta, _ = frontmatter.read(a)
        except frontmatter.FrontmatterError as e:
            errors.append(f"{rel(a)}: bad frontmatter: {e}")
            continue
        name = (meta or {}).get("name")
        if name != a.stem or not NAME_RE.match(a.stem):
            errors.append(f"{rel(a)}: name {name!r} must match the file name and be lowercase-hyphenated")
        if not (meta or {}).get("description"):
            errors.append(f"{rel(a)}: missing description")
    print(f"agents: {len(agents)} checked")


def check_scope() -> None:
    for p in (BASE / "skills").rglob("*"):
        if p.is_dir() and OUT_OF_SCOPE.search(p.name):
            errors.append(f"{rel(p)}: out-of-scope stack directory")


def check_agents_routing() -> None:
    """Every backticked name in the last column of AGENTS.md's routing table must be a skill."""
    agents = ROOT / "AGENTS.md"
    if not agents.is_file():
        return
    names = {p.parent.name for p in (BASE / "skills").rglob("SKILL.md")}
    checked = 0
    text = agents.read_text(encoding="utf-8")
    block = kit_block(text)  # a project's own tables outside the managed block are not ours to judge
    first_line = text[: text.find(block)].count("\n") + 1 if block in text else 1
    for lineno, line in enumerate(block.splitlines(), first_line):
        if not line.startswith("|") or set(line) <= set("|-: "):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2 or cells[-1] == "Load":
            continue
        for token in re.findall(r"`([^`]+)`", cells[-1]):
            checked += 1
            if token not in names:
                errors.append(f"AGENTS.md:{lineno}: routing table names unknown skill `{token}`")
    print(f"AGENTS.md routing: {checked} skill references checked")


def check_adapters() -> None:
    if TARGET_MODE:
        cmd = [sys.executable, str(BASE / "scripts" / "sync.py"), "--source", str(BASE), "--out", str(ROOT), "--check"]
    else:
        cmd = [sys.executable, str(ROOT / "scripts" / "sync.py"), "--check"]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
    if r.returncode != 0:
        errors.append("adapters: " + (r.stdout + r.stderr).strip().replace("\n", "\n    "))
    else:
        print("adapters: in sync")


def description_of(skill_md: Path):
    try:
        meta, _ = frontmatter.read(skill_md)
    except frontmatter.FrontmatterError:
        return None
    desc = (meta or {}).get("description")
    return desc if isinstance(desc, str) else None


def check_descriptions() -> None:
    """Original skills (no SOURCE.md) keep short descriptions; vendored ones stay verbatim."""
    long_ones = 0
    for skill_md in sorted((BASE / "skills").rglob("SKILL.md")):
        desc = description_of(skill_md)
        if desc is None or (skill_md.parent / "SOURCE.md").is_file():
            continue
        if len(desc) > ORIGINAL_DESC_LIMIT:
            long_ones += 1
            errors.append(f"{rel(skill_md)}: description is {len(desc)} chars (original skills must stay <= {ORIGINAL_DESC_LIMIT})")
    print(f"descriptions: original skills limited to {ORIGINAL_DESC_LIMIT} chars ({long_ones} over)")


def manifest_members(profile: dict) -> dict:
    """kind -> set of kit-relative paths a profile claims (skills are folder paths)."""
    out = {"skills": set(), "rules": set(), "style_guides": set(), "agents": set(), "templates": set(), "hooks": set()}
    out["templates"] |= set(profile.get("seeds", {}).values())  # seed sources are templates too
    for kind in out:
        for pattern in profile.get(kind, []):
            for p in BASE.glob(pattern):
                if kind == "skills":
                    if (p / "SKILL.md").is_file():
                        out[kind].add(p.relative_to(BASE).as_posix())
                elif p.is_file() and p.name != "README.md":
                    out[kind].add(p.relative_to(BASE).as_posix())
    return out


def check_manifest() -> None:
    path = BASE / "profiles.json"
    if not path.is_file():
        errors.append("profiles.json is missing")
        return
    try:
        profiles = json.loads(path.read_text(encoding="utf-8"))["profiles"]
    except (ValueError, KeyError) as e:
        errors.append(f"profiles.json: {e}")
        return
    if "shared" not in profiles:
        errors.append("profiles.json: the always-installed profile `shared` is missing")
    universe = {
        "skills": {p.parent.relative_to(BASE).as_posix() for p in (BASE / "skills").rglob("SKILL.md")},
        "rules": {p.relative_to(BASE).as_posix() for p in (BASE / "rules").rglob("*.md") if p.name != "README.md"},
        "style_guides": {p.relative_to(BASE).as_posix() for p in (BASE / "style-guide").glob("*.md")},
        "agents": {p.relative_to(BASE).as_posix() for p in (BASE / "agents").glob("*.md") if p.name != "README.md"},
        "templates": {p.relative_to(BASE).as_posix() for p in (BASE / "templates").rglob("*.md")},
        "hooks": {p.relative_to(BASE).as_posix() for p in (BASE / "hooks").glob("*.py")},
    }
    owners = {kind: {} for kind in universe}
    for name, prof in profiles.items():
        for req in prof.get("requires", []):
            if req not in profiles:
                errors.append(f"profiles.json: {name} requires unknown profile {req!r}")
        for kind in universe:
            for pattern in prof.get(kind, []):
                if not any(True for _ in BASE.glob(pattern)):
                    errors.append(f"profiles.json: {name}: pattern {pattern!r} matches nothing")
        for dest, src in prof.get("seeds", {}).items():
            if not (BASE / src).is_file():
                errors.append(f"profiles.json: {name}: seed source {src} for {dest} does not exist")
        for kind, members in manifest_members(prof).items():
            for m in members:
                owners[kind].setdefault(m, []).append(name)
    for kind, items in universe.items():
        for item in sorted(items):
            who = owners[kind].get(item, [])
            if not who:
                errors.append(f"profiles.json: {item} belongs to no profile")
            elif len(who) > 1:
                errors.append(f"profiles.json: {item} belongs to several profiles ({', '.join(who)})")
    for name, prof in profiles.items():  # description budget per profile (warning only)
        total = sum(len(description_of(BASE / s / "SKILL.md") or "") for s in manifest_members(prof)["skills"])
        if total > PROFILE_DESC_WARN:
            warnings.append(f"profile {name}: skill descriptions total {total} chars (> {PROFILE_DESC_WARN}); they load on every session")
    print(f"manifest: {len(profiles)} profiles, {sum(len(v) for v in universe.values())} items assigned")


def always_on_chars(base: Path, root: Path) -> tuple:
    """(kit chars, project chars): AGENTS.md block + CLAUDE.md block + kit alwaysApply rules."""
    kit = 0
    project = 0
    for name in ("AGENTS.md", "CLAUDE.md"):
        f = root / name
        if f.is_file():
            text = f.read_text(encoding="utf-8")
            block = kit_block(text)
            kit += len(block)
            project += len(text) - len(block)
    rule_dirs = [(base / "rules", True)]
    if TARGET_MODE:
        rule_dirs.append((root / "docs" / "agents" / "rules", False))
    for d, is_kit in rule_dirs:
        if not d.is_dir():
            continue
        for r in d.rglob("*.md"):
            if r.name == "README.md":
                continue
            try:
                meta, body = frontmatter.read(r)
            except frontmatter.FrontmatterError:
                continue
            if (meta or {}).get("alwaysApply"):
                if is_kit:
                    kit += len(body)
                else:
                    project += len(body)
    return kit, project


def check_budget() -> None:
    kit, project = always_on_chars(BASE, ROOT)
    if kit > ALWAYS_ON_LIMIT:
        errors.append(f"always-on context is {kit} chars (> {ALWAYS_ON_LIMIT}): trim AGENTS.md / CLAUDE.md / alwaysApply rules")
    if TARGET_MODE and kit + project > ALWAYS_ON_TOTAL_WARN:
        warnings.append(f"always-on context incl. project content is {kit + project} chars (> {ALWAYS_ON_TOTAL_WARN})")
    print(f"budget: always-on kit context {kit}/{ALWAYS_ON_LIMIT} chars" + (f", project {project}" if TARGET_MODE else ""))


def check_python39() -> None:
    n = 0
    for folder in ("scripts", "tests", "hooks"):
        for f in sorted((ROOT / folder).glob("*.py")) if (ROOT / folder).is_dir() else []:
            n += 1
            try:
                ast.parse(f.read_text(encoding="utf-8"), filename=str(f), feature_version=(3, 9))
            except SyntaxError as e:
                errors.append(f"{rel(f)}:{e.lineno}: not valid Python 3.9 syntax ({e.msg})")
    print(f"python 3.9 syntax: {n} files parsed (library APIs are not checked)")


# ---- target mode


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def check_lock() -> None:
    lock_path = ROOT / ".agent-sync.json"
    if not lock_path.is_file():
        errors.append(".agent-sync.json is missing (run the installer)")
        return
    try:
        lock = json.loads(lock_path.read_text(encoding="utf-8"))
    except ValueError as e:
        errors.append(f".agent-sync.json: {e}")
        return
    if not lock.get("kit") or not lock.get("profiles") or not isinstance(lock.get("files"), dict):
        errors.append(".agent-sync.json: kit / profiles / files missing; reinstall the kit")
        return
    modified = missing = 0
    for key, recorded in sorted(lock["files"].items()):
        file, _, marker = key.partition("#")
        path = ROOT / file
        if not path.is_file():
            errors.append(f"{file}: recorded in .agent-sync.json but missing")
            missing += 1
            continue
        data = path.read_bytes()
        if marker:
            text = data.decode("utf-8", errors="replace")
            block = find_kit_block(text, file)
            if block is None:
                errors.append(f"{file}: agent-kit block is missing")
                continue
            data = block.encode("utf-8")
        if sha(data) != recorded:
            modified += 1
            warnings.append(f"{key}: edited locally (differs from the installed kit version)")
    pending = sorted(p for p in BASE.rglob("*.new")) + [ROOT / f for f in ("AGENTS.md.new", "CLAUDE.md.new", ".gitignore.new") if (ROOT / f).exists()]
    for p in pending:
        warnings.append(f"{p.relative_to(ROOT).as_posix()}: unresolved update conflict; merge it and delete the .new file")
    print(f"lock: {len(lock['files'])} recorded items, {missing} missing, {modified} edited locally; profiles {', '.join(lock['profiles'])}")


def check_style_refs() -> None:
    guides = BASE / "style-guide"
    sources = [p for p in BASE.rglob("*.md") if "__pycache__" not in p.parts]
    for name in ("AGENTS.md", "CLAUDE.md"):
        if (ROOT / name).is_file():
            sources.append(ROOT / name)
    docs = ROOT / "docs" / "agents"
    if docs.is_dir():
        sources += list(docs.rglob("*.md"))
    count = 0
    for doc in sources:
        text = kit_block(doc.read_text(encoding="utf-8")) if doc.name in ("AGENTS.md", "CLAUDE.md") else doc.read_text(encoding="utf-8")
        for m in STYLE_REF_RE.finditer(text):
            count += 1
            if not (guides / m.group(1)).is_file():
                errors.append(f"{rel(doc)}: references style guide {m.group(1)} which is not installed")
    print(f"style guides: {count} references checked")


def check_installed_descriptions() -> None:
    total = sum(len(description_of(p) or "") for p in (BASE / "skills").rglob("SKILL.md"))
    if total > INSTALLED_DESC_WARN:
        warnings.append(f"installed skill descriptions total {total} chars (> {INSTALLED_DESC_WARN}); consider fewer profiles")
    print(f"descriptions: installed skills total {total} chars")


def run_boilerplate() -> None:
    check_skills()
    check_rules()
    check_agents()
    check_links()
    check_scope()
    check_agents_routing()
    check_manifest()
    check_descriptions()
    check_budget()
    check_python39()
    check_adapters()


def run_target() -> None:
    if not BASE.is_dir():
        errors.append(f"{KIT_DIR}/ not found in {ROOT}")
        return
    check_lock()
    check_skills()
    check_rules()
    check_agents()
    check_links()
    check_agents_routing()
    check_style_refs()
    check_installed_descriptions()
    check_budget()
    check_adapters()


def main() -> int:
    global ROOT, BASE, TARGET_MODE
    ap = argparse.ArgumentParser(description="Validate the boilerplate, or a project with the kit installed (--target).")
    ap.add_argument("--target", type=Path, help="project root that contains .agent-kit/")
    args = ap.parse_args()
    if args.target:
        ROOT = args.target.resolve()
        BASE = ROOT / KIT_DIR
        TARGET_MODE = True
        run_target()
    else:
        run_boilerplate()
    for w in warnings:
        print(f"warning: {w}")
    for e in errors:
        print(f"ERROR: {e}")
    print("OK" if not errors else f"{len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
