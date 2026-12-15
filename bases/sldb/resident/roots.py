"""Which store a command line is about, read without importing sldb: the root of the project
the working directory belongs to, or the one an option names."""

from __future__ import annotations

import os


def store_root(start_dir: str, explicit: str | None = None) -> str | None:
    """The project root whose `.sldb` a command uses: `explicit` when given, else the nearest
    ancestor of `start_dir` holding `desk/` or `.git` (where the CLIs stop looking), if it
    holds a `.sldb` directory."""
    if explicit:
        root = os.path.abspath(os.path.join(start_dir, explicit))
        return root if os.path.isdir(os.path.join(root, ".sldb")) else None
    current = os.path.realpath(start_dir)
    while not _boundary(current) and os.path.dirname(current) != current:
        current = os.path.dirname(current)
    return current if _boundary(current) and os.path.isdir(os.path.join(current, ".sldb")) else None


def _boundary(directory: str) -> bool:
    return os.path.isdir(os.path.join(directory, "desk")) or os.path.exists(os.path.join(directory, ".git"))


def option_value(argv: list[str], *names: str) -> str | None:
    """The value of the first `--name value` or `--name=value` in argv, before a bare `--`."""
    for i, token in enumerate(argv):
        if token == "--":
            return None
        for name in names:
            if token == name and i + 1 < len(argv):
                return argv[i + 1]
            if token.startswith(name + "="):
                return token[len(name) + 1:]
    return None
