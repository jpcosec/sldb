"""How a placed path is written back: relative to this project's root, or as `alias:path` under
a linked store; and whether a path sits under a base."""

from __future__ import annotations

from pathlib import Path, PurePosixPath


def relative_names(root: Path, base: Path, name: str | None) -> list[tuple[str, ...]]:
    """How `base` is named after the ecosystem folder: its path relative to it, its folder
    name, and its link name -- each a prefix a foreign absolute path may carry."""
    names: list[tuple[str, ...]] = []
    try:
        names.append(base.relative_to(root.parent).parts)
    except ValueError:
        pass
    for candidate in (base.name, name):
        if candidate and (candidate,) not in names:
            names.append((candidate,))
    return names


def format_placed(root: Path, candidates: list[tuple[Path, str | None]], base: Path, rest: PurePosixPath) -> tuple[str | None, str]:
    if rest.as_posix() == ".":
        return None, "the path is a repository root itself, which a relative or linked reference cannot name"
    if base == root:
        return rest.as_posix(), ""
    name = next((name for candidate, name in candidates if candidate == base), None)
    return (f"{name}:{rest.as_posix()}" if name else None), "" if name else "the linked store has no name to reference it by"


def path_under(path: Path, base: Path) -> PurePosixPath | None:
    try:
        return PurePosixPath(path.relative_to(base).as_posix())
    except ValueError:
        return None
