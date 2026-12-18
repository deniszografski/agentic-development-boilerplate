"""Tests for scripts/install.py (stdlib unittest; run: python3 -m unittest discover -s tests -v).

Every test works on a throw-away copy of the boilerplate (so "upstream" can be
mutated) and installs into a temp project directory.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
_BASE_IGNORE = shutil.ignore_patterns(".git", ".cursor", "__pycache__", "tests", ".agent-sync.json")


def IGNORE(directory, names):
    """Copy the boilerplate without generated output; only .claude/settings.json is source."""
    ignored = set(_BASE_IGNORE(directory, names))
    if Path(directory) == REPO / ".claude":
        ignored |= {n for n in names if n != "settings.json"}
    return ignored


class InstallTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)
        self.kit = self.tmp / "kit"
        shutil.copytree(REPO, self.kit, ignore=IGNORE)
        self.target = self.tmp / "project"
        self.target.mkdir()

    # -- helpers
    def run_install(self, *args, target=None, expect=0):
        cmd = [sys.executable, str(self.kit / "scripts" / "install.py"), *args]
        r = subprocess.run(cmd, capture_output=True, text=True, cwd=str(target or self.target))
        self.assertEqual(r.returncode, expect, f"{cmd}\n{r.stdout}\n{r.stderr}")
        return r.stdout + r.stderr

    def install(self, profiles, *extra, expect=0):
        return self.run_install("install", str(self.target), "--profiles", profiles, *extra, expect=expect)

    def update(self, *extra, expect=0):
        return self.run_install("update", str(self.target), *extra, expect=expect)

    def lock(self) -> dict:
        return json.loads((self.target / ".agent-sync.json").read_text(encoding="utf-8"))

    def validate(self) -> str:
        r = subprocess.run(
            [sys.executable, str(self.target / ".agent-kit" / "scripts" / "validate.py"), "--target", "."],
            capture_output=True, text=True, cwd=str(self.target),
        )
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r.stdout

    def snapshot(self) -> dict:
        return {
            p.relative_to(self.target).as_posix(): p.read_bytes()
            for p in sorted(self.target.rglob("*")) if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts
        }

    def skills(self) -> set:
        return {p.name for p in (self.target / ".agent-kit" / "skills").rglob("*") if (p / "SKILL.md").is_file()}

    def write_upstream(self, rel: str, text: str) -> None:
        (self.kit / rel).write_text(text, encoding="utf-8")


class ProfileTests(InstallTestCase):
    def test_each_profile_alone(self) -> None:
        expect = {
            "angular-web": ("angular-best-practices", "swiftui-pro"),
            "ios": ("swiftui-pro", "angular-best-practices"),
            "android": ("compose-expert", "swiftui-pro"),
        }
        for profile, (has, lacks) in expect.items():
            with self.subTest(profile=profile):
                shutil.rmtree(self.target)
                self.target.mkdir()
                self.install(profile)
                skills = self.skills()
                self.assertIn(has, skills)
                self.assertNotIn(lacks, skills)
                self.assertIn("clean-code", skills)  # shared is always there
                self.assertEqual(self.lock()["profiles"], ["shared", profile])
                self.validate()

    def test_ionic_pulls_in_angular_web(self) -> None:
        self.install("ionic")
        self.assertEqual(self.lock()["profiles"], ["shared", "angular-web", "ionic"])
        self.assertTrue({"ionic-angular", "angular-developer"} <= self.skills())
        self.validate()

    def test_ios_and_android(self) -> None:
        self.install("ios,android")
        self.assertTrue({"swiftui-pro", "compose-expert"} <= self.skills())
        self.assertNotIn("angular-developer", self.skills())
        self.validate()

    def test_unknown_profile_fails(self) -> None:
        out = self.install("cobol", expect=1)
        self.assertIn("unknown profile", out)

    def test_lock_contents(self) -> None:
        self.install("ios")
        lock = self.lock()
        self.assertTrue(lock["copy"])
        self.assertFalse(lock["cursor_skills"])
        self.assertEqual(lock["kit"]["version"], (REPO / "VERSION").read_text().strip())
        self.assertFalse(lock["options"]["stop_hook"])
        self.assertIn(".agent-kit/skills/mobile/ios/swiftui-pro/SKILL.md", lock["files"])
        self.assertIn("AGENTS.md#agent-kit", lock["files"])

    def test_dry_run_writes_nothing(self) -> None:
        out = self.install("ios", "--dry-run")
        self.assertIn("dry run", out)
        self.assertEqual(list(self.target.iterdir()), [])

    def test_removing_a_profile_deletes_unedited_files(self) -> None:
        self.install("ios,android")
        self.update("--profiles", "ios")
        self.assertNotIn("compose-expert", self.skills())
        self.assertFalse((self.target / ".claude" / "skills" / "compose-expert").exists())
        self.assertFalse((self.target / ".claude" / "rules" / "mobile" / "android").exists())
        self.assertEqual(self.lock()["profiles"], ["shared", "ios"])
        self.validate()

    def test_adding_a_profile(self) -> None:
        self.install("ios")
        self.update("--profiles", "ios,android")
        self.assertIn("compose-expert", self.skills())
        self.validate()


class ContentTests(InstallTestCase):
    def test_routing_and_book_rows_are_filtered(self) -> None:
        self.install("ios")
        agents = (self.target / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("`swiftui-pro`", agents)
        for gone in ("angular-best-practices", "javascript-eloquent", "ionic-expert", "compose-expert"):
            self.assertNotIn(gone, agents)
        index = (self.target / ".agent-kit/references/books/INDEX.md").read_text(encoding="utf-8")
        self.assertIn("clean-code", index)
        self.assertNotIn("javascript-eloquent", index)

    def test_web_keeps_javascript_row(self) -> None:
        self.install("angular-web")
        index = (self.target / ".agent-kit/references/books/INDEX.md").read_text(encoding="utf-8")
        self.assertIn("javascript-eloquent", index)
        self.assertNotIn("swiftui-pro", (self.target / "AGENTS.md").read_text(encoding="utf-8"))

    def test_style_guide_paths_are_rewritten(self) -> None:
        self.install("angular-web")
        text = (self.target / ".agent-kit/rules/web/styles.md").read_text(encoding="utf-8")
        self.assertIn("`.agent-kit/style-guide/scss.md`", text)
        self.assertNotIn("`style-guide/", text)
        self.assertTrue((self.target / ".agent-kit/style-guide/scss.md").is_file())

    def test_gitignore_block_does_not_hide_the_kit(self) -> None:
        self.install("ios")
        text = (self.target / ".gitignore").read_text(encoding="utf-8")
        self.assertIn(".env", text)
        self.assertIn("settings.local.json", text)
        if shutil.which("git") is None:
            self.skipTest("git not available")
        subprocess.run(["git", "init", "-q"], cwd=self.target, check=True)
        r = subprocess.run(["git", "check-ignore", ".agent-kit", ".claude", ".cursor", ".claude/settings.json",
                            ".agent-kit/skills/shared/clean-code/SKILL.md", ".cursor/rules/shared/tests.mdc"],
                           cwd=self.target, capture_output=True, text=True)
        self.assertEqual(r.stdout.strip(), "")
        r = subprocess.run(["git", "check-ignore", ".env", ".claude/settings.local.json"], cwd=self.target, capture_output=True, text=True)
        self.assertEqual(sorted(r.stdout.split()), [".claude/settings.local.json", ".env"])

    def test_project_rule_renders_into_both_adapters(self) -> None:
        self.install("ios")
        rule = self.target / "docs" / "agents" / "rules" / "api.md"
        rule.parent.mkdir(parents=True)
        rule.write_text('---\ndescription: "API conventions"\nglobs:\n  - "**/api/**"\nalwaysApply: false\n---\n\nUse the shared client.\n', encoding="utf-8")
        self.update()
        claude = (self.target / ".claude/rules/project/api.md").read_text(encoding="utf-8")
        cursor = (self.target / ".cursor/rules/project/api.mdc").read_text(encoding="utf-8")
        self.assertIn("Use the shared client.", claude)
        self.assertIn('globs: **/api/**', cursor)
        self.assertIn("docs/agents/rules/api.md", claude)
        self.validate()
        rule.unlink()
        self.update()
        self.assertFalse((self.target / ".claude/rules/project/api.md").exists())

    def test_project_rule_without_frontmatter_fails_early(self) -> None:
        self.install("ios")
        rule = self.target / "docs" / "agents" / "rules" / "bad.md"
        rule.parent.mkdir(parents=True)
        rule.write_text("No frontmatter here.\n", encoding="utf-8")
        rel = ".agent-kit/skills/shared/clean-code/SKILL.md"
        self.write_upstream("skills/shared/clean-code/SKILL.md", (self.kit / "skills/shared/clean-code/SKILL.md").read_text(encoding="utf-8") + "\nnew\n")
        before = self.snapshot()
        out = self.update(expect=1)
        self.assertIn("docs/agents/rules/bad.md", out)
        self.assertIn("alwaysApply", out)
        self.assertEqual(before, self.snapshot())  # nothing was written
        self.assertNotIn("new", (self.target / rel).read_text(encoding="utf-8").splitlines()[-1])

    def test_always_on_budget_failure_is_reported(self) -> None:
        self.install("ios")
        agents = self.target / "AGENTS.md"
        text = agents.read_text(encoding="utf-8")
        agents.write_text(text.replace("<!-- agent-kit:end -->", "x" * 9000 + "\n<!-- agent-kit:end -->"), encoding="utf-8")
        r = subprocess.run([sys.executable, str(self.target / ".agent-kit/scripts/validate.py"), "--target", "."],
                           capture_output=True, text=True, cwd=str(self.target))
        self.assertEqual(r.returncode, 1)
        self.assertIn("always-on context", r.stdout)


class IdempotenceAndUpdateTests(InstallTestCase):
    def test_reinstall_changes_nothing(self) -> None:
        self.install("ionic,ios")
        before = self.snapshot()
        out = self.install("ionic,ios")
        self.assertEqual(before, self.snapshot())
        self.assertNotIn("CONFLICT", out)
        self.update()
        self.assertEqual(before, self.snapshot())

    def test_unedited_file_updates_normally(self) -> None:
        self.install("ios")
        rel = "skills/shared/clean-code/SKILL.md"
        self.write_upstream(rel, (self.kit / rel).read_text(encoding="utf-8") + "\nUpstream addition.\n")
        self.update()
        self.assertIn("Upstream addition.", (self.target / ".agent-kit" / rel).read_text(encoding="utf-8"))
        self.assertIn("Upstream addition.", (self.target / ".claude/skills/clean-code/SKILL.md").read_text(encoding="utf-8"))
        self.assertFalse(list(self.target.rglob("*.new")))
        self.validate()

    def test_local_edit_with_upstream_change_conflicts(self) -> None:
        self.install("ios")
        rel = "skills/shared/clean-code/SKILL.md"
        mine = self.target / ".agent-kit" / rel
        mine.write_text(mine.read_text(encoding="utf-8") + "\nLocal note.\n", encoding="utf-8")
        self.write_upstream(rel, (self.kit / rel).read_text(encoding="utf-8") + "\nUpstream addition.\n")
        out = self.update(expect=2)
        self.assertIn("CONFLICT", out)
        self.assertIn("Local note.", mine.read_text(encoding="utf-8"))
        new = Path(str(mine) + ".new")
        self.assertIn("Upstream addition.", new.read_text(encoding="utf-8"))
        self.assertNotIn("Local note.", new.read_text(encoding="utf-8"))
        self.assertIn(".new", self.run_install("status", str(self.target)))

    def test_local_edit_without_upstream_change_is_kept(self) -> None:
        self.install("ios")
        mine = self.target / ".agent-kit/skills/shared/clean-code/SKILL.md"
        mine.write_text(mine.read_text(encoding="utf-8") + "\nLocal note.\n", encoding="utf-8")
        self.update()
        self.assertIn("Local note.", mine.read_text(encoding="utf-8"))
        self.assertFalse(Path(str(mine) + ".new").exists())
        self.validate()  # an edit only warns

    def test_deleted_managed_file_is_restored(self) -> None:
        self.install("ios")
        gone = self.target / ".agent-kit/skills/shared/clean-code/SKILL.md"
        gone.unlink()
        self.update()
        self.assertTrue(gone.is_file())

    def test_file_removed_upstream(self) -> None:
        self.install("ios")
        rules = self.kit / "rules/shared"
        (rules / "secrets-and-config.md").unlink()
        edited = self.target / ".agent-kit/rules/shared/tests.md"
        edited.write_text(edited.read_text(encoding="utf-8") + "\nmine\n", encoding="utf-8")
        (rules / "tests.md").unlink()
        # manifest globs still match something else, so only these two files disappear
        out = self.update()
        self.assertFalse((self.target / ".agent-kit/rules/shared/secrets-and-config.md").exists())
        self.assertTrue(edited.exists())  # edited files are kept, and now belong to the project
        self.assertIn("project-owned", out)
        self.assertNotIn(".agent-kit/rules/shared/tests.md", self.lock()["files"])

    def test_agents_md_block_follows_upstream(self) -> None:
        self.install("ios")
        agents = (self.kit / "AGENTS.md").read_text(encoding="utf-8")
        self.write_upstream("AGENTS.md", agents.replace("## Stack", "## Stack (changed)"))
        self.update()
        self.assertIn("## Stack (changed)", (self.target / "AGENTS.md").read_text(encoding="utf-8"))

    def test_status_reports_available_update(self) -> None:
        self.install("ios")
        rel = "skills/shared/git-workflow/SKILL.md"
        self.write_upstream(rel, (self.kit / rel).read_text(encoding="utf-8") + "\nmore\n")
        out = self.run_install("status", str(self.target))
        self.assertIn("update available", out)
        self.assertIn("git-workflow", out)


class PreservationTests(InstallTestCase):
    def test_seed_files_are_never_overwritten(self) -> None:
        notes = self.target / "docs" / "agents" / "notes.md"
        notes.parent.mkdir(parents=True)
        notes.write_text("my notes\n", encoding="utf-8")
        self.install("ios")
        self.assertEqual(notes.read_text(encoding="utf-8"), "my notes\n")
        agents = self.target / "AGENTS.md"
        text = agents.read_text(encoding="utf-8")
        agents.write_text(text.replace("- Build: `TODO`", "- Build: `make`"), encoding="utf-8")
        notes.write_text("edited\n", encoding="utf-8")
        self.update()
        self.assertIn("- Build: `make`", agents.read_text(encoding="utf-8"))
        self.assertEqual(notes.read_text(encoding="utf-8"), "edited\n")

    def test_existing_agents_md_and_settings_are_preserved(self) -> None:
        (self.target / "AGENTS.md").write_text("# My project\n\nRun `make test`.\n", encoding="utf-8")
        (self.target / "CLAUDE.md").write_text("Be concise.\n", encoding="utf-8")
        (self.target / ".gitignore").write_text("node_modules/\n", encoding="utf-8")
        (self.target / ".claude").mkdir()
        (self.target / ".claude" / "settings.json").write_text(
            json.dumps({"model": "opus", "permissions": {"allow": ["Bash(make test)"], "deny": ["Read(**/.env)"]},
                        "hooks": {"Stop": []}}), encoding="utf-8")
        self.install("ios")
        agents = (self.target / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("# My project", agents)
        self.assertIn("Run `make test`.", agents)
        self.assertIn("<!-- agent-kit:begin", agents)
        self.assertNotIn("TODO", agents)  # no stub is added to an existing file
        self.assertIn("Be concise.", (self.target / "CLAUDE.md").read_text(encoding="utf-8"))
        self.assertIn("@AGENTS.md", (self.target / "CLAUDE.md").read_text(encoding="utf-8"))
        self.assertTrue((self.target / ".gitignore").read_text(encoding="utf-8").startswith("node_modules/\n"))
        settings = json.loads((self.target / ".claude/settings.json").read_text(encoding="utf-8"))
        self.assertEqual(settings["model"], "opus")
        self.assertEqual(settings["hooks"]["Stop"], [])  # the user's own (empty) entry is left alone
        self.assertIn("PreToolUse", settings["hooks"])
        self.assertIn("Bash(make test)", settings["permissions"]["allow"])
        self.assertIn("Bash(python3 .agent-kit/scripts/validate.py --target .)", settings["permissions"]["allow"])
        self.assertEqual(settings["permissions"]["deny"].count("Read(**/.env)"), 1)
        before = self.snapshot()
        self.update()
        self.assertEqual(before, self.snapshot())
        self.validate()

    def test_project_text_around_the_block_survives_updates(self) -> None:
        self.install("ios")
        agents = self.target / "AGENTS.md"
        agents.write_text("# Intro\n\n" + agents.read_text(encoding="utf-8") + "\n## Domain\n\nOrders.\n", encoding="utf-8")
        self.write_upstream("AGENTS.md", (self.kit / "AGENTS.md").read_text(encoding="utf-8").replace("## Stack", "## Stack v2"))
        self.update()
        text = agents.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("# Intro"))
        self.assertIn("Orders.", text)
        self.assertIn("## Stack v2", text)

    def test_refuses_to_overwrite_unrecorded_files(self) -> None:
        stray = self.target / ".agent-kit" / "README.md"
        stray.parent.mkdir(parents=True)
        stray.write_text("not ours\n", encoding="utf-8")
        out = self.install("ios", expect=1)
        self.assertIn("refusing", out)
        self.assertEqual(stray.read_text(encoding="utf-8"), "not ours\n")
        self.assertFalse((self.target / "AGENTS.md").exists())
        self.install("ios", "--force")
        self.assertNotEqual(stray.read_text(encoding="utf-8"), "not ours\n")

    def test_generated_files_are_never_edited_by_hand_marker(self) -> None:
        self.install("ios")
        text = (self.target / ".claude/rules/mobile/ios/swift.md").read_text(encoding="utf-8")
        self.assertIn("by scripts/sync.py", text)


class Phase2Tests(InstallTestCase):
    def settings(self) -> dict:
        return json.loads((self.target / ".claude/settings.json").read_text(encoding="utf-8"))

    def kit_commands(self, settings: dict) -> list:
        return sorted(
            h["command"].split("/")[-1].rstrip('"')
            for groups in settings.get("hooks", {}).values() for g in groups for h in g["hooks"]
            if ".agent-kit/hooks/" in h["command"]
        )

    def test_seeds_review_and_notes_without_overwriting(self) -> None:
        (self.target / "REVIEW.md").write_text("my policy\n", encoding="utf-8")
        self.install("ios")
        self.assertEqual((self.target / "REVIEW.md").read_text(encoding="utf-8"), "my policy\n")
        notes = self.target / "docs/agents/notes.md"
        self.assertIn("docs/sdlc", notes.read_text(encoding="utf-8"))
        notes.write_text("mine\n", encoding="utf-8")
        self.update()
        self.assertEqual(notes.read_text(encoding="utf-8"), "mine\n")
        self.assertNotIn("REVIEW.md", self.lock()["files"])  # seeds are not managed

    def test_review_md_seeded_on_fresh_install(self) -> None:
        self.install("ios")
        self.assertIn("Risk tiers", (self.target / "REVIEW.md").read_text(encoding="utf-8"))

    def test_sdlc_templates_hooks_and_verifier_are_installed(self) -> None:
        self.install("ios")
        for rel in ("templates/sdlc/intent.md", "templates/sdlc/spec.md", "templates/sdlc/plan.md",
                    "templates/sdlc/verification.md", "hooks/guard_bash.py", "hooks/guard_paths.py",
                    "hooks/stop_checks.py", "agents/verifier.md"):
            self.assertTrue((self.target / ".agent-kit" / rel).is_file(), rel)
        self.assertFalse((self.target / ".agent-kit/templates/REVIEW.md").exists())
        for tool in (".claude", ".cursor"):
            self.assertTrue((self.target / tool / "agents/verifier.md").is_file(), tool)
        verifier = (self.target / ".claude/agents/verifier.md").read_text(encoding="utf-8")
        self.assertIn('tools: "Read, Grep, Glob, Bash"', verifier)
        self.validate()

    def test_hooks_registered_idempotently_without_stop_hook(self) -> None:
        self.install("ios")
        settings = self.settings()
        self.assertEqual(self.kit_commands(settings), ["guard_bash.py", "guard_paths.py"])
        self.assertFalse(self.lock()["options"]["stop_hook"])
        before = self.snapshot()
        self.update()
        self.assertEqual(before, self.snapshot())
        deny = settings["permissions"]["deny"]
        for rule in ("Edit(**/.env)", "Write(**/.env)", "Edit(**/*.keystore)", "Write(**/secrets/**)"):
            self.assertIn(rule, deny)

    def test_user_hooks_survive_and_stop_hook_toggles(self) -> None:
        (self.target / ".claude").mkdir()
        mine = {"hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "echo mine"}]}],
                          "Stop": [{"hooks": [{"type": "command", "command": "echo my-stop"}]}]}}
        (self.target / ".claude/settings.json").write_text(json.dumps(mine), encoding="utf-8")
        self.install("ios", "--stop-hook")
        settings = self.settings()
        self.assertEqual(self.kit_commands(settings), ["guard_bash.py", "guard_paths.py", "stop_checks.py"])
        self.assertTrue(self.lock()["options"]["stop_hook"])
        cmds = [h["command"] for g in settings["hooks"]["PreToolUse"] + settings["hooks"]["Stop"] for h in g["hooks"]]
        self.assertIn("echo mine", cmds)
        self.assertIn("echo my-stop", cmds)
        before = self.snapshot()
        self.update()  # keeps the recorded option
        self.assertEqual(before, self.snapshot())
        self.update("--no-stop-hook")
        settings = self.settings()
        self.assertEqual(self.kit_commands(settings), ["guard_bash.py", "guard_paths.py"])
        self.assertIn("echo my-stop", [h["command"] for g in settings["hooks"]["Stop"] for h in g["hooks"]])
        self.assertFalse(self.lock()["options"]["stop_hook"])

    def test_boilerplate_settings_register_the_hooks(self) -> None:
        settings = json.loads((REPO / ".claude/settings.json").read_text(encoding="utf-8"))
        text = json.dumps(settings["hooks"])
        self.assertIn("hooks/guard_bash.py", text)
        self.assertIn("hooks/guard_paths.py", text)
        self.assertNotIn("stop_checks", text)


class HookScriptTests(unittest.TestCase):
    def run_hook(self, name: str, payload, raw: str = None, env: dict = None):
        stdin = raw if raw is not None else json.dumps(payload)
        e = dict(os.environ)
        e.pop("AGENT_KIT_ALLOW_GIT_WRITE", None)
        e.update(env or {})
        r = subprocess.run([sys.executable, str(REPO / "hooks" / name)], input=stdin, capture_output=True, text=True, env=e)
        return r.returncode, r.stderr

    def bash(self, command: str, **kw):
        return self.run_hook("guard_bash.py", {"tool_name": "Bash", "tool_input": {"command": command}}, **kw)[0]

    def edit(self, path: str):
        return self.run_hook("guard_paths.py", {"tool_name": "Edit", "tool_input": {"file_path": path}})[0]

    def test_git_write_commands_are_blocked(self) -> None:
        verbs = ("commit -m x", "push", "-C repo push origin main", "add . && git commit -am y")
        cmds = ["git " + v for v in verbs] + ['bash -c "git ' + "push" + '"', "GIT_AUTHOR_NAME=x git " + "commit"]
        for cmd in cmds:
            with self.subTest(cmd=cmd):
                self.assertEqual(self.bash(cmd), 2)
        code, err = self.run_hook("guard_bash.py", {"tool_input": {"command": "git " + "commit"}})
        self.assertEqual(code, 2)
        self.assertIn("commits manually", err)

    def test_other_commands_are_allowed(self) -> None:
        for cmd in ("git status", "git diff --stat", "git log --oneline", 'echo "git ' + 'commit"', "ls", "npm test"):
            with self.subTest(cmd=cmd):
                self.assertEqual(self.bash(cmd), 0)

    def test_escape_hatch(self) -> None:
        self.assertEqual(self.bash("git " + "commit -m x", env={"AGENT_KIT_ALLOW_GIT_WRITE": "1"}), 0)

    def test_malformed_input_is_allowed(self) -> None:
        for name in ("guard_bash.py", "guard_paths.py", "stop_checks.py"):
            for raw in ("", "not json", "[]", "{}", '{"tool_input": 5}', '{"tool_input": {"command": 7}}'):
                with self.subTest(hook=name, raw=raw):
                    self.assertEqual(self.run_hook(name, None, raw=raw)[0], 0)

    def test_path_guard(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        gen = root / ".claude/rules/web"
        gen.mkdir(parents=True)
        (gen / "styles.md").write_text("<!-- Generated from rules/x by scripts/sync.py - edit the source -->\n", encoding="utf-8")
        (root / ".claude/rules/mine.md").write_text("my own rule\n", encoding="utf-8")
        copy = root / ".claude/skills/clean-code"
        copy.mkdir(parents=True)
        (copy / ".synced-from").write_text("x\n", encoding="utf-8")
        (copy / "SKILL.md").write_text("x\n", encoding="utf-8")
        self.assertEqual(self.edit(str(gen / "styles.md")), 2)
        self.assertEqual(self.edit(str(copy / "SKILL.md")), 2)
        self.assertEqual(self.edit(str(root / ".claude/rules/mine.md")), 0)  # not generated
        self.assertEqual(self.edit(str(root / ".claude/settings.json")), 0)
        self.assertEqual(self.edit(str(root / "src/app.ts")), 0)
        for secret in (".env", ".env.local", "app/release.keystore", "secrets/a.json", "k.p8"):
            with self.subTest(secret=secret):
                self.assertEqual(self.edit(str(root / secret)), 2)
        self.assertEqual(self.edit(str(root / ".env.example")), 0)

    def test_stop_hook_does_not_loop(self) -> None:
        self.assertEqual(self.run_hook("stop_checks.py", {"stop_hook_active": True, "cwd": str(REPO)})[0], 0)
        with tempfile.TemporaryDirectory() as d:  # no kit here: nothing to check
            self.assertEqual(self.run_hook("stop_checks.py", {"cwd": d})[0], 0)


if __name__ == "__main__":
    unittest.main()
