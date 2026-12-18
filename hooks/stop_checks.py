#!/usr/bin/env python3
"""Claude Code Stop hook (opt-in: `install.py --stop-hook`, recorded in options.stop_hook).

When the agent is about to stop and kit-related files changed (the kit folder,
docs/agents/rules, generated adapters, AGENTS.md / CLAUDE.md), run the kit's own
validation and keep the agent working if it fails (exit 2, stderr goes to the
agent). It never loops: when `stop_hook_active` is true it allows the stop.
Anything unexpected (bad input, no git, timeout) allows the stop (fail-open).
Python 3.9+, standard library only.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys

WATCHED = [".agent-kit", "docs/agents/rules", ".claude", ".cursor", "AGENTS.md", "CLAUDE.md"]


def run(cmd, cwd, timeout=90):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)


def main() -> int:
    try:
        data = json.load(sys.stdin)
        if data.get("stop_hook_active"):
            return 0
        root = data.get("cwd") or os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
        if os.path.isfile(os.path.join(root, ".agent-kit", "scripts", "validate.py")):
            cmd = [sys.executable, os.path.join(root, ".agent-kit", "scripts", "validate.py"), "--target", root]
        elif os.path.isfile(os.path.join(root, "scripts", "validate.py")) and os.path.isfile(os.path.join(root, "profiles.json")):
            cmd = [sys.executable, os.path.join(root, "scripts", "validate.py")]
        else:
            return 0
        changed = run(["git", "status", "--porcelain", "--"] + WATCHED, root, 20)
        if changed.returncode != 0 or not changed.stdout.strip():
            return 0
        result = run(cmd, root)
        if result.returncode == 0:
            return 0
        tail = "\n".join((result.stdout + result.stderr).strip().splitlines()[-15:])
        sys.stderr.write("Kit validation failed; fix it before stopping:\n" + tail + "\n")
        return 2
    except Exception:
        return 0


if __name__ == "__main__":
    sys.exit(main())
