#!/usr/bin/env python3
"""Vendor curated upstream Agent Skills into skills/ at pinned commits.

Every vendored skill folder is rebuilt from scratch on each run: the upstream
repo is fetched at the pinned SHA, the skill path is copied (minus excluded
files), extra files are bundled, patches are applied, the upstream license is
copied in, and a SOURCE.md is written. Never hand-edit a vendored folder;
change the manifest or the patches below and re-run.

Usage:
    python3 scripts/vendor.py                 # fetch pinned SHAs into a temp cache
    python3 scripts/vendor.py --src DIR       # reuse clones in DIR/<owner>_<repo>
    python3 scripts/vendor.py --only web/core-web-vitals

To update an upstream: bump its "sha" (and "retrieved"), re-run, review the
diff, and fix any patch the script reports as no longer matching.

Standard library only. Requires git on PATH.
"""

from __future__ import annotations

import argparse
import fnmatch
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"

# --------------------------------------------------------------------------
# Upstream repositories (pinned)
# --------------------------------------------------------------------------

UPSTREAMS = {
    "angular/skills": {
        "sha": "dc7f943cf55ccc7bb8bf8abe88ca0ecd2a53afde",
        "retrieved": "2026-12-11",
        "license": "MIT",
        # angular/skills ships no LICENSE file. Its README states the content is
        # generated from angular/angular skills/dev-skills/ (BUILD_INFO names the
        # source commit below), and angular/angular is MIT. We ship that LICENSE.
        "license_url": "https://raw.githubusercontent.com/angular/angular/"
        "5dd2c450a1caaaadb11ccdb9b323b3f152883375/LICENSE",
        "license_note": "Generated from angular/angular `skills/dev-skills/` "
        "(commit 5dd2c450a1caaaadb11ccdb9b323b3f152883375, per upstream BUILD_INFO); "
        "LICENSE is angular/angular's MIT license.",
    },
    "anthropics/skills": {
        "sha": "c82f95bc9d46711013adb11f692bcd915f559ce0",
        "retrieved": "2026-12-11",
        "license": "Apache-2.0",
        "license_in_skill": "LICENSE.txt",
    },
    "addyosmani/web-quality-skills": {
        "sha": "afa8da942115f2961fdbfa80807ea0b232ff6c00",
        "retrieved": "2026-12-11",
        "license": "MIT",
        "license_file": "LICENSE",
    },
    "capawesome-team/skills": {
        "sha": "c78c0c7739ded48de988bb088e242c8d5cec25ed",
        "retrieved": "2026-12-11",
        "license": "MIT",
        "license_file": "LICENSE",
    },
    "twostraws/SwiftUI-Agent-Skill": {
        "sha": "f2920b63995263f57b3e198674e89a602efba6d2",
        "retrieved": "2026-12-11",
        "license": "MIT",
        "license_file": "LICENSE",
    },
    "twostraws/Swift-Concurrency-Agent-Skill": {
        "sha": "bee3f69ba17142da148d3c5406f148ed62592b69",
        "retrieved": "2026-12-11",
        "license": "MIT",
        "license_file": "LICENSE",
    },
    "aldefy/compose-skill": {
        "sha": "6e838c050468b8e4c1988f121033775326d38f20",
        "retrieved": "2026-12-11",
        "license": "MIT",
        "license_file": "LICENSE",
    },
    "haidrrrry/compose-kotlin-agent-skills": {
        "sha": "3851303e27882f02a75809dab1deeb7deecdf50c",
        "retrieved": "2026-12-11",
        "license": "MIT",
        "license_file": "LICENSE",
    },
}

# Always dropped from every vendored skill: tool-specific metadata we don't use
# (Codex agents/*.yaml, plugin manifests) and decorative assets.
DEFAULT_EXCLUDES = [".git", ".git/*", ".DS_Store", ".claude-plugin", ".claude-plugin/*"]

COMPOSE_RAW = (
    "https://raw.githubusercontent.com/aldefy/compose-skill/"
    "6e838c050468b8e4c1988f121033775326d38f20/skills/compose-expert/references/source-code/"
)
COMPOSE_NOTE = (
    "> **Vendoring note:** the `references/source-code/` receipts (~2.3 MB of androidx and\n"
    "> compose-multiplatform-core source) are not bundled in this boilerplate. Every\n"
    "> `source-code/` path below points to the pinned upstream copy; fetch it only when\n"
    "> you need implementation-level proof.\n"
)

# --------------------------------------------------------------------------
# Skills to vendor. dest is relative to skills/.
#   exclude: globs relative to the skill folder
#   extra:   (repo-relative source, skill-relative dest) files to bundle
#   patches: ("replace", file, old, new[, count])  exact, must match `count` times
#            ("regex",   file, pattern, repl, min_count)
#   mods:    human-readable list of modifications for SOURCE.md
# --------------------------------------------------------------------------

SKILLS = [
    # ---------------- web ----------------
    {
        "dest": "web/angular-developer",
        "repo": "angular/skills",
        "path": "angular-developer",
    },
    {
        "dest": "web/angular-new-app",
        "repo": "angular/skills",
        "path": "angular-new-app",
    },
    {
        "dest": "web/frontend-design",
        "repo": "anthropics/skills",
        "path": "skills/frontend-design",
    },
    {
        "dest": "web/webapp-testing",
        "repo": "anthropics/skills",
        "path": "skills/webapp-testing",
    },
    {
        "dest": "web/web-accessibility",
        "repo": "addyosmani/web-quality-skills",
        "path": "skills/accessibility",
        "patches": [
            ("replace", "SKILL.md", "name: accessibility\n", "name: web-accessibility\n"),
            (
                "replace",
                "SKILL.md",
                "- [Web Quality Audit](../web-quality-audit/SKILL.md)\n",
                "- [Web Quality Audit](https://github.com/addyosmani/web-quality-skills/tree/"
                "afa8da942115f2961fdbfa80807ea0b232ff6c00/skills/web-quality-audit) (not vendored)\n",
            ),
        ],
        "mods": [
            "Renamed `accessibility` to `web-accessibility` (folder and `name:`) so the name is "
            "unambiguous next to iOS/Android skills.",
            "Link to the non-vendored `web-quality-audit` skill now points upstream.",
        ],
    },
    {
        "dest": "web/core-web-vitals",
        "repo": "addyosmani/web-quality-skills",
        "path": "skills/core-web-vitals",
        "patches": [
            ("regex", "SKILL.md", r"\]\(\.\./performance/", "](../web-performance/", 3),
        ],
        "mods": ["Links to the sibling `performance` skill rewritten to `../web-performance/`."],
    },
    {
        "dest": "web/web-performance",
        "repo": "addyosmani/web-quality-skills",
        "path": "skills/performance",
        "patches": [
            ("replace", "SKILL.md", "name: performance\n", "name: web-performance\n"),
        ],
        "mods": ["Renamed `performance` to `web-performance` (folder and `name:`)."],
    },
    # ---------------- mobile / ionic ----------------
    {
        "dest": "mobile/ionic/ionic-expert",
        "repo": "capawesome-team/skills",
        "path": "skills/ionic-expert",
    },
    {
        "dest": "mobile/ionic/ionic-app-development",
        "repo": "capawesome-team/skills",
        "path": "skills/ionic-app-development",
    },
    {
        "dest": "mobile/ionic/ionic-angular",
        "repo": "capawesome-team/skills",
        "path": "skills/ionic-angular",
    },
    {
        "dest": "mobile/ionic/ionic-app-creation",
        "repo": "capawesome-team/skills",
        "path": "skills/ionic-app-creation",
    },
    {
        "dest": "mobile/ionic/capacitor-app-development",
        "repo": "capawesome-team/skills",
        "path": "skills/capacitor-app-development",
    },
    {
        "dest": "mobile/ionic/capacitor-angular",
        "repo": "capawesome-team/skills",
        "path": "skills/capacitor-angular",
    },
    {
        "dest": "mobile/ionic/capacitor-plugins",
        "repo": "capawesome-team/skills",
        "path": "skills/capacitor-plugins",
    },
    # ---------------- mobile / ios ----------------
    {
        "dest": "mobile/ios/swiftui-pro",
        "repo": "twostraws/SwiftUI-Agent-Skill",
        "path": "swiftui-pro",
        "exclude": ["agents", "agents/*", "assets", "assets/*"],
        "mods": ["Dropped `agents/` (Codex metadata) and `assets/` (icons)."],
    },
    {
        "dest": "mobile/ios/swift-concurrency-pro",
        "repo": "twostraws/Swift-Concurrency-Agent-Skill",
        "path": "swift-concurrency-pro",
        "exclude": ["agents", "agents/*", "assets", "assets/*", "skills", "skills/*"],
        "mods": [
            "Dropped `agents/`, `assets/`, and the nested Claude-plugin copy under `skills/` "
            "(a second SKILL.md with the same name); the portable top-level SKILL.md is kept.",
        ],
    },
    # ---------------- mobile / android ----------------
    {
        "dest": "mobile/android/compose-expert",
        "repo": "aldefy/compose-skill",
        "path": "skills/compose-expert",
        "exclude": ["agents", "agents/*", "references/source-code", "references/source-code/*"],
        "patches": [
            (
                "regex",
                "SKILL.md",
                r"`references/source-code/([a-z0-9-]+\.md)`",
                "`" + COMPOSE_RAW + r"\1`",
                12,
            ),
            (
                "replace",
                "SKILL.md",
                "## Source Code Receipts\n",
                "## Source Code Receipts\n\n" + COMPOSE_NOTE,
            ),
            (
                "replace",
                "SKILL.md",
                "read from `references/source-code/`",
                "read from the upstream `source-code/` receipts (" + COMPOSE_RAW + ")",
            ),
            (
                "replace",
                "SKILL.md",
                "`references/source-code/`:",
                "upstream `references/source-code/` (not vendored; URLs below):",
            ),
            (
                "replace",
                "SKILL.md",
                "first, then cite `source-code/` for implementation proof when receipts matter.",
                "first, then cite `source-code/` for implementation proof when receipts matter\n"
                "(not vendored here; see the note under \"Source Code Receipts\").",
            ),
            (
                "replace",
                "SKILL.md",
                "[MIGRATION.md](../docs/MIGRATION.md)",
                "[MIGRATION.md](https://github.com/aldefy/compose-skill/blob/"
                "6e838c050468b8e4c1988f121033775326d38f20/docs/MIGRATION.md)",
            ),
            ("regex", "references/paging.md", r"references/source-code/", COMPOSE_RAW, 1),
            ("regex", "references/paging-offline.md", r"references/source-code/", COMPOSE_RAW, 1),
            ("regex", "references/paging-mvi-testing.md", r"references/source-code/", COMPOSE_RAW, 2),
            ("regex", "references/navigation-migration.md", r"references/source-code/", COMPOSE_RAW, 2),
        ],
        "mods": [
            "Dropped `references/source-code/` (~2.3 MB of androidx / compose-multiplatform-core "
            "source, Apache-2.0) and `agents/`. Every `source-code/` path now points to the pinned "
            "upstream raw URL, with a note in SKILL.md.",
            "Link to the repo-level `docs/MIGRATION.md` (outside the skill folder) now points upstream.",
        ],
    },
    {
        "dest": "mobile/android/android-kotlin-architecture",
        "repo": "haidrrrry/compose-kotlin-agent-skills",
        "path": "skills/android-kotlin-architecture",
        "extra": [
            ("references/01-architecture.md", "references/01-architecture.md"),
            ("references/04-coroutines-flow.md", "references/04-coroutines-flow.md"),
            ("references/05-hilt-di.md", "references/05-hilt-di.md"),
            ("references/06-room-db.md", "references/06-room-db.md"),
        ],
        "patches": [
            (
                "replace",
                "SKILL.md",
                "Parent kit: [`../../SKILL.md`](../../SKILL.md) · Index: [`../../AGENTS.md`](../../AGENTS.md)",
                "Parent kit (not vendored): https://github.com/haidrrrry/compose-kotlin-agent-skills/tree/"
                "3851303e27882f02a75809dab1deeb7deecdf50c",
            ),
            ("regex", "SKILL.md", r"\.\./\.\./references/", "references/", 8),
            (
                "replace",
                "SKILL.md",
                "    val items: List<ItemUi> = emptyList(),\n",
                "    val searchQuery: String = \"\",\n    val items: List<ItemUi> = emptyList(),\n",
            ),
        ],
        "mods": [
            "Bundled the four parent-kit references this sub-skill links to "
            "(`references/01,04,05,06-*.md`) and rewrote `../../references/` links to `references/`.",
            "Parent-kit / index links now point upstream.",
            "Sample fix: added `searchQuery` to `FeatureUiState` (the sample called "
            "`it.copy(searchQuery = query)` on a state without that field).",
        ],
    },
]

# --------------------------------------------------------------------------


def run(cmd: list[str], cwd: Path | None = None) -> str:
    return subprocess.run(cmd, cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def checkout(repo: str, sha: str, src: Path | None, cache: Path) -> Path:
    """Return a working tree of `repo` at `sha`."""
    dirname = repo.replace("/", "_")
    if src is not None:
        candidate = src / dirname
        if candidate.is_dir():
            head = run(["git", "rev-parse", "HEAD"], cwd=candidate)
            if head == sha:
                return candidate
            print(f"  ! {candidate} is at {head[:12]}, expected {sha[:12]}; fetching instead")
    dest = cache / dirname
    if dest.is_dir():
        return dest
    dest.mkdir(parents=True)
    run(["git", "init", "-q"], cwd=dest)
    run(["git", "remote", "add", "origin", f"https://github.com/{repo}.git"], cwd=dest)
    run(["git", "fetch", "-q", "--depth", "1", "origin", sha], cwd=dest)
    run(["git", "checkout", "-q", "FETCH_HEAD"], cwd=dest)
    return dest


def ignore_factory(skill_root: Path, patterns: list[str]):
    def ignore(dirpath: str, names: list[str]) -> set[str]:
        rel_dir = Path(dirpath).relative_to(skill_root)
        ignored = set()
        for name in names:
            rel = (rel_dir / name).as_posix()
            if rel.startswith("./"):
                rel = rel[2:]
            if any(fnmatch.fnmatch(rel, p) or fnmatch.fnmatch(name, p) for p in patterns):
                ignored.add(name)
        return ignored

    return ignore


def apply_patch(skill_dir: Path, patch: tuple) -> None:
    kind, rel = patch[0], patch[1]
    path = skill_dir / rel
    text = path.read_text(encoding="utf-8")
    if kind == "replace":
        old, new = patch[2], patch[3]
        count = patch[4] if len(patch) > 4 else 1
        found = text.count(old)
        if found != count:
            raise SystemExit(f"patch mismatch in {path}: expected {count}x {old!r}, found {found}")
        text = text.replace(old, new)
    elif kind == "regex":
        pattern, repl, min_count = patch[2], patch[3], patch[4]
        text, n = re.subn(pattern, repl, text)
        if n < min_count:
            raise SystemExit(f"patch mismatch in {path}: expected >= {min_count}x /{pattern}/, found {n}")
    else:
        raise SystemExit(f"unknown patch kind {kind}")
    path.write_text(text, encoding="utf-8")


def write_license(skill_dir: Path, repo_dir: Path, upstream: dict) -> str:
    if "license_in_skill" in upstream:
        name = upstream["license_in_skill"]
        if not (skill_dir / name).is_file():
            raise SystemExit(f"expected {name} inside {skill_dir}")
        return name
    if "license_file" in upstream:
        shutil.copyfile(repo_dir / upstream["license_file"], skill_dir / "LICENSE")
        return "LICENSE"
    with urllib.request.urlopen(upstream["license_url"], timeout=30) as resp:  # noqa: S310
        (skill_dir / "LICENSE").write_bytes(resp.read())
    return "LICENSE"


def write_source_md(skill_dir: Path, spec: dict, upstream: dict, license_name: str) -> None:
    repo, sha = spec["repo"], upstream["sha"]
    mods = spec.get("mods") or ["None; files are byte-identical to upstream."]
    lines = [
        "# Source",
        "",
        "Vendored by `scripts/vendor.py`. Do not edit files in this folder by hand:",
        "change the manifest or patches in the script and re-run it.",
        "",
        f"- **Upstream:** https://github.com/{repo}/tree/{sha}/{spec['path']}",
        f"- **Commit:** `{sha}`",
        f"- **Retrieved:** {upstream['retrieved']}",
        f"- **License:** {upstream['license']} (see `{license_name}`)",
    ]
    if "license_note" in upstream:
        lines.append(f"- **Provenance:** {upstream['license_note']}")
    lines += ["", "## Modifications", ""] + [f"- {m}" for m in mods] + [""]
    (skill_dir / "SOURCE.md").write_text("\n".join(lines), encoding="utf-8")


def vendor(spec: dict, src: Path | None, cache: Path) -> None:
    upstream = UPSTREAMS[spec["repo"]]
    repo_dir = checkout(spec["repo"], upstream["sha"], src, cache)
    skill_src = repo_dir / spec["path"]
    if not (skill_src / "SKILL.md").is_file():
        raise SystemExit(f"{skill_src}/SKILL.md not found")
    dest = SKILLS_DIR / spec["dest"]
    if dest.exists():
        shutil.rmtree(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    excludes = DEFAULT_EXCLUDES + spec.get("exclude", [])
    shutil.copytree(skill_src, dest, ignore=ignore_factory(skill_src, excludes))
    for rel_src, rel_dest in spec.get("extra", []):
        target = dest / rel_dest
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(repo_dir / rel_src, target)
    for patch in spec.get("patches", []):
        apply_patch(dest, patch)
    # Any symlink left behind would point outside the vendored tree.
    for p in dest.rglob("*"):
        if p.is_symlink():
            raise SystemExit(f"symlink in vendored output: {p}")
    license_name = write_license(dest, repo_dir, upstream)
    write_source_md(dest, spec, upstream, license_name)
    print(f"  vendored {spec['dest']}  <-  {spec['repo']}@{upstream['sha'][:12]}:{spec['path']}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--src", type=Path, help="directory holding existing <owner>_<repo> clones")
    parser.add_argument("--only", action="append", help="vendor only this dest (repeatable)")
    args = parser.parse_args()

    specs = [s for s in SKILLS if not args.only or s["dest"] in args.only]
    if args.only and len(specs) != len(args.only):
        known = {s["dest"] for s in SKILLS}
        print(f"unknown --only value(s): {sorted(set(args.only) - known)}", file=sys.stderr)
        return 2
    with tempfile.TemporaryDirectory(prefix="vendor-skills-") as tmp:
        for spec in specs:
            vendor(spec, args.src, Path(tmp))
    print(f"done: {len(specs)} skill(s). Next: python3 scripts/sync.py && python3 scripts/validate.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
