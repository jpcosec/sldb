"""Forward one command to a store's resident, or say it must run in process."""

from __future__ import annotations

from pathlib import Path

from sldb.ports.resident_client import forward


def forward_to_resident(app: str, entry: str, argv: list[str], root: str | Path | None, code_dirs: list[str], hooks: str | None = None) -> int | None:
    """Run `entry()` with `argv` in the resident of the store at `root`; None when it must run in process.

    `code_dirs` are the packages whose files the resident watches. Standard library only
    underneath, so a CLI entry point can call this first and still start in milliseconds.
    """
    return forward(app, entry, argv, str(root) if isinstance(root, Path) else root, code_dirs, hooks)
