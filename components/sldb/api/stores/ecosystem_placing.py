"""Placing an absolute path that does not exist here by the ecosystem folder (the folder that holds
this project): what follows it names this project or a linked store."""

from __future__ import annotations

from pathlib import Path, PurePosixPath
from sldb.api.stores.placed_path import format_placed, relative_names


def resolve_foreign(root: Path, candidates: list[tuple[Path, str | None]], path: Path) -> tuple[str | None, str]:
    """Place a path that is not here by the ecosystem folder (the folder holding this project)."""
    ecosystem = root.parent.name
    parts = path.parts[1:]
    marks = [i for i, part in enumerate(parts) if part == ecosystem]
    if not marks:
        return None, f"the path does not exist here and has no '{ecosystem}' folder to place it by"
    found = dict(placed for i in marks if (placed := _placed(root, candidates, parts[i + 1:])) is not None)
    if len(found) != 1:
        return None, _unplaced_reason(ecosystem, parts, marks, candidates, found)
    ((base, rest),) = found.items()
    return format_placed(root, candidates, base, rest)


def _placed(root: Path, candidates: list[tuple[Path, str | None]], suffix: tuple[str, ...]) -> tuple[Path, PurePosixPath] | None:
    """`(base, rest)`: the candidate whose name the path after the ecosystem folder starts with
    (the longest match), and what follows it; None when no candidate matches."""
    best: tuple[Path, int] | None = None
    for base, name in candidates:
        for rel in relative_names(root, base, name):
            if rel and tuple(suffix[:len(rel)]) == rel and (best is None or len(rel) > best[1]):
                best = (base, len(rel))
    if best is None:
        return None
    base, taken = best
    return base, PurePosixPath(*suffix[taken:]) if suffix[taken:] else PurePosixPath(".")


def _unplaced_reason(ecosystem: str, parts: tuple[str, ...], marks: list[int], candidates: list[tuple[Path, str | None]], found: dict) -> str:
    """Why the path could not be placed: no candidate matched, or more than one did."""
    if not found:
        tail = "/".join(parts[marks[-1] + 1:]) or "(nothing)"
        return f"what follows '{ecosystem}' ({tail}) names neither this project nor a linked store"
    names = ", ".join(sorted(name or base.name for base, name in candidates if base in found))
    return f"ambiguous: '{ecosystem}' appears more than once and places the path in {names}"
