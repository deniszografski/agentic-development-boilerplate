"""Minimal YAML-frontmatter reader (stdlib only).

Handles what SKILL.md and rule files use: top-level `key: value` scalars (plain or
quoted), block scalars (`>`, `|`, with optional `-`/`+`), inline lists
(`[a, b]`), block lists (`- item`), and booleans. Nested mappings (e.g.
`metadata:`) are captured as raw indented text and not interpreted.
"""

from __future__ import annotations

import re
from pathlib import Path

_KEY = re.compile(r"^([A-Za-z0-9_-]+):(?:\s+(.*))?$")


class FrontmatterError(ValueError):
    pass


def split(text: str) -> tuple[str | None, str]:
    """Return (frontmatter_text or None, body)."""
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---", 4)
    if end == -1:
        raise FrontmatterError("unterminated frontmatter")
    after = text.find("\n", end + 4)
    body = "" if after == -1 else text[after + 1 :]
    return text[4:end], body


def _scalar(raw: str):
    raw = raw.strip()
    if raw in ("true", "True"):
        return True
    if raw in ("false", "False"):
        return False
    if len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in "\"'":
        inner = raw[1:-1]
        return inner.replace('\\"', '"') if raw[0] == '"' else inner.replace("''", "'")
    if raw.startswith("[") and raw.endswith("]"):
        inner = raw[1:-1].strip()
        return [_scalar(p) for p in inner.split(",")] if inner else []
    return raw


def parse(fm: str) -> dict:
    data: dict = {}
    lines = fm.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        if line[0] in " \t":
            raise FrontmatterError(f"unexpected indentation: {line!r}")
        m = _KEY.match(line)
        if not m:
            raise FrontmatterError(f"cannot parse line: {line!r}")
        key, rest = m.group(1), (m.group(2) or "").strip()
        i += 1
        block = []
        while i < len(lines) and (not lines[i].strip() or lines[i][0] in " \t"):
            block.append(lines[i])
            i += 1
        while block and not block[-1].strip():
            block.pop()
        if rest and rest[0] in ">|":
            stripped = [b.strip() for b in block]
            if rest[0] == ">":
                paragraphs, cur = [], []
                for s in stripped:
                    if s:
                        cur.append(s)
                    else:
                        paragraphs.append(" ".join(cur))
                        cur = []
                paragraphs.append(" ".join(cur))
                data[key] = "\n".join(paragraphs).strip()
            else:
                data[key] = "\n".join(stripped).strip()
        elif rest:
            data[key] = _scalar(rest)
        elif block and all(b.strip().startswith("- ") or not b.strip() for b in block):
            data[key] = [_scalar(b.strip()[2:]) for b in block if b.strip()]
        elif block:
            data[key] = {"__raw__": "\n".join(block)}
        else:
            data[key] = None
    return data


def read(path: Path) -> tuple[dict | None, str]:
    text = path.read_text(encoding="utf-8")
    fm, body = split(text)
    return (parse(fm) if fm is not None else None), body
