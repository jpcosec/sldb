"""Command lines and environments for the two tools under measure."""

from __future__ import annotations

import os
import sys
from pathlib import Path

from sldb.store import package_version as _pv
from sldb_bench.operations import COMMANDS

#: A directory inside the sldb checkout that runs the benchmark (for its git sha):
#: the `components` root holding this `sldb` portion, or `site-packages` if installed.
SLDB_SRC = Path(_pv.__file__).resolve().parents[2]
#: Every root holding a portion of the namespace package `sldb`, for subprocesses.
SLDB_ROOTS = os.pathsep.join([str(SLDB_SRC), str(SLDB_SRC.parent / "bases")]) if SLDB_SRC.name == "components" else str(SLDB_SRC)


def argv_for(op: str, deskops: str) -> list[str]:
    tool, args = COMMANDS[op]
    head = [sys.executable, "-m", "sldb"] if tool == "sldb" else [deskops]
    return head + args


def env_for(op: str, xdg: Path) -> dict[str, str]:
    """sldb runs from SLDB_SRC; deskops runs as installed, with its own sldb (no PYTHONPATH)."""
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    env["XDG_CACHE_HOME"] = str(xdg)
    if COMMANDS[op][0] == "sldb":
        env["PYTHONPATH"] = SLDB_ROOTS
    return env
