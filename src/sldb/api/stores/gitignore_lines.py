"""The lines sldb owns in the project's `.gitignore`: `.sldb_cache/` and `.sldb/core/` in (the
SQLite index lives in `.sldb/core/` since 2026-12-07), `.sldb/runtime/` out.

The file edited is the one at the project root, the parent of `.sldb/`. `stores init` adds the
cache line when no line already says it. Every other line, comments included, is kept as it is:
this file is the owner's, and sldb only tends its own patterns.
"""

from __future__ import annotations

from pathlib import Path

CACHE_LINE = ".sldb_cache/"
INDEX_LINE = ".sldb/core/"


def pattern_of(line: str) -> str | None:
    """A line's pattern without leading or trailing slashes; None for a blank line or a comment."""
    text = line.strip()
    if not text or text.startswith("#"):
        return None
    return text.strip("/")


def ensure_cache_ignored(gitignore: Path) -> bool:
    """Add `.sldb_cache/` and `.sldb/core/` unless a line already names each; True when one was added."""
    lines = _lines(gitignore)
    missing = [line for line in (CACHE_LINE, INDEX_LINE) if not any(pattern_of(have) == line.strip("/") for have in lines)]
    if not missing:
        return False
    _write(gitignore, [*lines, *missing])
    return True


def _lines(gitignore: Path) -> list[str]:
    return gitignore.read_text(encoding="utf-8").splitlines() if gitignore.is_file() else []


def _write(gitignore: Path, lines: list[str]) -> None:
    gitignore.write_text("\n".join(lines) + "\n", encoding="utf-8")
