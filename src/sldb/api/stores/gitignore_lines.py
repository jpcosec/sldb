"""The lines sldb owns in the project's `.gitignore`: `.sldb_cache/` and `.sldb/core/` in (the
SQLite index lives in `.sldb/core/` since 2026-12-07), `.sldb/runtime/` out.

The file edited is the one at the project root, the parent of `.sldb/`. `stores init` adds the
cache line when no line already says it; `stores migrate-layout` also drops the two lines that
ignored the old split. Every other line, comments included, is kept as it is: this file is
the owner's, and sldb only tends its own three patterns.
"""

from __future__ import annotations

from pathlib import Path

CACHE_LINE = ".sldb_cache/"
INDEX_LINE = ".sldb/core/"
_OLD_SPLIT = frozenset({".sldb/runtime"})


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


def rewrite_for_split(gitignore: Path) -> dict:
    """Drop the line ignoring `.sldb/runtime/`, add `.sldb_cache/` and `.sldb/core/` where it was
    (at the end when there was none) unless a line already names each, keep everything else verbatim."""
    kept, removed, slot = _without_old_split(_lines(gitignore))
    missing = [line for line in (CACHE_LINE, INDEX_LINE) if not any(pattern_of(have) == line.strip("/") for have in kept)]
    at = len(kept) if slot is None else slot
    kept[at:at] = missing
    added = CACHE_LINE in missing
    if removed or missing:
        _write(gitignore, kept)
    return {"path": str(gitignore), "removed": removed, "added": added}


def _without_old_split(lines: list[str]) -> tuple[list[str], list[str], int | None]:
    """`(kept, removed, slot)`: the lines kept, the ones dropped, and where the first dropped one was."""
    kept, removed, slot = [], [], None
    for line in lines:
        if pattern_of(line) in _OLD_SPLIT:
            removed.append(line)
            slot = len(kept) if slot is None else slot
        else:
            kept.append(line)
    return kept, removed, slot


def _lines(gitignore: Path) -> list[str]:
    return gitignore.read_text(encoding="utf-8").splitlines() if gitignore.is_file() else []


def _write(gitignore: Path, lines: list[str]) -> None:
    gitignore.write_text("\n".join(lines) + "\n", encoding="utf-8")
