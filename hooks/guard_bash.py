#!/usr/bin/env python3
"""Claude Code PreToolUse hook (matcher: Bash): block the agent's `git commit` and `git push`.

The user checks and commits manually. Reads the hook JSON from stdin
(`tool_input.command`). Exit 2 blocks the call and sends stderr to the agent;
exit 0 allows. Malformed or unexpected input is allowed (fail-open).

Best effort, not a security boundary: it looks for git [global options] commit|push
at a command position (start of line, after ; & | ( or $(, or inside sh -c "...").
The user can set AGENT_KIT_ALLOW_GIT_WRITE=1 in the environment that starts the
agent to switch the guard off. Python 3.9+, standard library only.
"""

from __future__ import annotations

import json
import os
import re
import sys

BLOCKED = ("commit", "push")
_OPTS = r"(?:\s+(?:-C\s+\S+|-c\s+\S+|--[A-Za-z-]+(?:=\S+)?|-[pP]))*"
_POSITION = r"(?:^|[;&|(\n]|\$\(|\b(?:ba|z|da)?sh\s+-\w*c\s+[\"'])\s*"
_PREFIX = r"(?:(?:\w+=\S*|sudo|command|env|exec|time|nohup)\s+)*"
PATTERN = re.compile(_POSITION + _PREFIX + r"git" + _OPTS + r"\s+(" + "|".join(BLOCKED) + r")\b")


def blocked_subcommand(command: str):
    m = PATTERN.search(command)
    return m.group(1) if m else None


def main() -> int:
    if os.environ.get("AGENT_KIT_ALLOW_GIT_WRITE") == "1":
        return 0
    try:
        data = json.load(sys.stdin)
        command = data["tool_input"]["command"]
        if not isinstance(command, str):
            return 0
    except Exception:  # malformed input: never get in the way
        return 0
    sub = blocked_subcommand(command)
    if sub:
        sys.stderr.write(
            f"Blocked: `git {sub}`. The user reviews and commits manually; "
            "ask the user to run it (or to set AGENT_KIT_ALLOW_GIT_WRITE=1 for this session).\n"
        )
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
