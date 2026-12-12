"""`python -m sldb.resident.start --socket S --entry module:function [--root R] [--idle N]
[--watch DIR]... [--hooks MODULE]`: one resident for one socket.

One per socket (so per store and per code/environment key, `sldb.resident.protocol`), guarded
by an exclusive `flock` on `<socket>.lock` held for its whole life: a second one exits at once.
It imports the entry point and the app's hooks once (`server.Resident`), then listens; given
`--root`, it also exits when the store at that root is deleted or replaced.
"""

from __future__ import annotations

import fcntl
import os
import signal
import socket
import sys

from sldb.resident.server import Resident

_OPTIONS = ("socket", "entry", "root", "idle", "watch", "hooks")
_USAGE = "usage: python -m sldb.resident.start --socket S --entry module:function [--root R] [--idle N] [--watch DIR]... [--hooks MODULE]"


def options(argv: list[str]) -> dict:
    """`--name value` pairs, `--watch` repeated (argparse is confined to another axis)."""
    if len(argv) % 2 or any(name.removeprefix("--") not in _OPTIONS for name in argv[::2]):
        raise SystemExit(_USAGE)
    pairs = list(zip(argv[::2], argv[1::2]))
    found: dict = {"root": None, "idle": "900", "hooks": None}
    found.update((name.removeprefix("--"), value) for name, value in pairs if name != "--watch")
    found["watch"] = [value for name, value in pairs if name == "--watch"]
    if "socket" not in found or "entry" not in found:
        raise SystemExit(_USAGE)
    return found


def main(argv: list[str] | None = None) -> int:
    args = options(sys.argv[1:] if argv is None else argv)
    os.makedirs(os.path.dirname(args["socket"]), mode=0o700, exist_ok=True)
    lock = _locked(args["socket"])
    if lock is None:
        return 0
    signal.signal(signal.SIGINT, signal.default_int_handler)
    resident = Resident(args["entry"], [os.path.realpath(w) for w in args["watch"]], float(args["idle"]), args["hooks"], args["root"])
    _serve(resident, args["socket"])
    os.close(lock)
    return 0


def _serve(resident: Resident, path: str) -> None:
    listener = _listen(path)
    try:
        resident.serve(listener)
    finally:
        listener.close()
        try:
            os.unlink(path)
        except OSError:
            pass


def _locked(path: str) -> int | None:
    fd = os.open(path + ".lock", os.O_RDWR | os.O_CREAT, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        os.close(fd)
        return None
    return fd


def _listen(path: str) -> socket.socket:
    if os.path.exists(path):
        os.unlink(path)  # left by a resident that died; the lock says none is alive
    listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    listener.bind(path)
    os.chmod(path, 0o600)
    listener.listen(64)
    return listener


if __name__ == "__main__":
    raise SystemExit(main())
