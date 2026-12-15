"""Start a resident for a socket, detached: its own session, no terminal, its stderr in
`<socket>.log` beside the socket. A second one started for the same socket exits at once
(`start` takes the lock)."""

from __future__ import annotations

import os
import sys

IDLE_ENV = "SLDB_RESIDENT_IDLE"
DEFAULT_IDLE_SECONDS = 900


def start(path: str, entry: str, root: str, code_dirs: list[str], hooks: str | None = None) -> None:
    import subprocess

    try:
        os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
        with open(path[:-len(".sock")] + ".log", "ab") as log:
            subprocess.Popen(command(path, entry, root, code_dirs, hooks), cwd=root, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                             stderr=log, start_new_session=True, close_fds=True)
    except OSError:
        pass  # no resident this time: the command runs in process all the same


def command(path: str, entry: str, root: str, code_dirs: list[str], hooks: str | None = None) -> list[str]:
    argv = [sys.executable, "-m", "sldb.resident.start", "--socket", path, "--entry", entry, "--root", root]
    argv += ["--idle", os.environ.get(IDLE_ENV, str(DEFAULT_IDLE_SECONDS))]
    return argv + [arg for d in code_dirs for arg in ("--watch", d)] + (["--hooks", hooks] if hooks else [])
