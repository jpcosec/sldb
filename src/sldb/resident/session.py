"""One forwarded command, run in the resident as the client would have run it in process.

For the command's duration the client's descriptors replace 0, 1 and 2 (so a subprocess the
command starts writes where the client's own output goes), `sys.std*` are rebuilt over them
the way the interpreter builds them at startup, and the client's cwd, environment and
`sys.argv` are in place. Everything is put back afterwards, whatever the command did.
"""

from __future__ import annotations

import io
import os
import sys
import traceback
from typing import Any, Callable


def run_command(entry: Callable[[], Any], header: dict, fds: list[int]) -> int:
    from sldb.ports.command_scope import command_scope

    saved = _enter(header, fds)
    try:
        with command_scope():
            return _call(entry)
    finally:
        _leave(saved)


def _enter(header: dict, fds: list[int]) -> dict:
    saved = {"fds": [os.dup(i) for i in (0, 1, 2)], "std": (sys.stdin, sys.stdout, sys.stderr),
             "cwd": os.getcwd(), "env": dict(os.environ), "argv": sys.argv}
    for target, fd in enumerate(fds):
        os.dup2(fd, target)
        os.close(fd)
    sys.stdin, sys.stdout, sys.stderr = _streams(header["env"])
    _context(header["cwd"], header["env"], [header.get("prog") or "", *header["argv"]])
    return saved


def _context(cwd: str, env: dict, argv: list[str]) -> None:
    os.chdir(cwd)
    os.environ.clear()
    os.environ.update(env)
    sys.argv = argv


def _leave(saved: dict) -> None:
    for stream in (sys.stdout, sys.stderr, sys.__stdout__, sys.__stderr__, *saved["std"][1:]):
        _flush(stream)
    sys.stdin, sys.stdout, sys.stderr = saved["std"]
    for target, fd in enumerate(saved["fds"]):
        os.dup2(fd, target)
        os.close(fd)
    _context(saved["cwd"], saved["env"], saved["argv"])


def _streams(env: dict) -> tuple[io.TextIOWrapper, io.TextIOWrapper, io.TextIOWrapper]:
    """stdin, stdout and stderr over descriptors 0-2, built as the interpreter builds them:
    the resident's own encodings (its key fixes the locale), stdout line-buffered on a
    terminal, stderr always line-buffered, both unbuffered under PYTHONUNBUFFERED."""
    unbuffered = env.get("PYTHONUNBUFFERED", "") != ""
    stdin = io.TextIOWrapper(io.BufferedReader(io.FileIO(0, "r", closefd=False)), encoding=sys.__stdin__.encoding if sys.__stdin__ else None,
                             errors=sys.__stdin__.errors if sys.__stdin__ else None)
    stdout = io.TextIOWrapper(io.BufferedWriter(io.FileIO(1, "w", closefd=False)), encoding=sys.__stdout__.encoding if sys.__stdout__ else None,
                              errors=sys.__stdout__.errors if sys.__stdout__ else None, line_buffering=os.isatty(1), write_through=unbuffered)
    stderr = io.TextIOWrapper(io.BufferedWriter(io.FileIO(2, "w", closefd=False)), encoding=sys.__stderr__.encoding if sys.__stderr__ else None,
                              errors="backslashreplace", line_buffering=True, write_through=unbuffered)
    return stdin, stdout, stderr


def _call(entry: Callable[[], Any]) -> int:
    """The exit status `python -m <app> argv` would have: SystemExit's code, the return value
    of `entry()` (which reads `sys.argv`, as `raise SystemExit(main())` does), 1 with the
    traceback for an exception, 130 for an interrupt."""
    try:
        return exit_status(entry())
    except SystemExit as exc:
        return exit_status(exc.code)
    except BaseException as exc:
        traceback.print_exc()
        return 130 if isinstance(exc, KeyboardInterrupt) else 1


def exit_status(code: Any) -> int:
    if code is None:
        return 0
    if isinstance(code, int):
        return code & 0xFF
    print(code, file=sys.stderr)
    return 1


def _flush(stream: Any) -> None:
    try:
        if stream is not None:
            stream.flush()
    except (OSError, ValueError):
        pass
