"""The thin client: forward one command to the store's resident, or say it must run in process.

Standard library only, so a CLI entry point that calls `forward` first starts in milliseconds.
`forward` returns the command's exit code when a resident ran it, and None when the caller
must run it in process: `SLDB_NO_RESIDENT` is set, there is no store, a descriptor is closed,
or no resident is listening yet (one is started in the background for the next command) or
the one listening runs code that changed on disk (it exits; a new one is started).
"""

from __future__ import annotations

import os
import socket
import sys

from sldb.ports.resident_protocol import RUNNING, recv_done, recv_exact, resident_key, send_request, socket_path
from sldb.ports.resident_spawn import start

DISABLE_ENV = "SLDB_NO_RESIDENT"


def disabled() -> bool:
    return os.environ.get(DISABLE_ENV, "") not in ("", "0")


def forward(app: str, entry: str, argv: list[str], root: str | None, code_dirs: list[str], hooks: str | None = None) -> int | None:
    """Run `entry()` with `argv` in the resident of the store at `root` (a directory holding
    `.sldb`); `code_dirs` are the packages whose files the resident watches."""
    if disabled() or root is None or not os.path.isdir(os.path.join(root, ".sldb")) or not _stdio_open():
        return None
    path = socket_path(root, resident_key(app, entry, code_dirs))
    status, code = _exchange(path, argv)
    if status != RUNNING:
        start(path, entry, root, code_dirs, hooks)  # none listening, stale, or going away
        return None
    return code


def _exchange(path: str, argv: list[str]) -> tuple[bytes | None, int | None]:
    """(status, exit code): None when nothing listens, b"" when it closed before taking the
    command (nothing ran)."""
    sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    with sock:
        try:
            sock.connect(path)
        except OSError:
            return None, None
        return _request(sock, argv)


def _request(sock: socket.socket, argv: list[str]) -> tuple[bytes, int | None]:
    header = {"argv": list(argv), "prog": sys.argv[0] if sys.argv else "", "cwd": os.getcwd(), "env": dict(os.environ)}
    try:
        send_request(sock, header, [0, 1, 2])
        status = recv_exact(sock, 1)
    except OSError:
        return b"", None
    return status, _result(sock) if status == RUNNING else None


def _result(sock: socket.socket) -> int:
    code = recv_done(sock)
    if code is None:
        print("sldb resident: the resident ended before the command finished", file=sys.stderr)
    return 1 if code is None else code


def _stdio_open() -> bool:
    try:
        for fd in (0, 1, 2):
            os.fstat(fd)
    except OSError:
        return False
    return True
