"""The resident's loop: one command at a time, until idle, told to stop, or stale.

Commands are serialized here, so on one store they never overlap (their write lock serializes
them across processes the same way). Before each one the resident compares the code on disk
with what it loaded (`fingerprint`): if anything moved it answers STALE and exits, and the
client runs the command in process and starts a fresh resident. Each command opens its store
through `open_store`, which runs the SQLite index's lstat sweep, so a hand edit or another
process's write is seen; before each command the resident puts back the process state a
command may leave behind (`process_state`) and runs the app's `before_command()`.
"""

from __future__ import annotations

import importlib
import signal
import socket
from typing import Any, Callable

from sldb.resident import fingerprint, protocol
from sldb.resident.abandon import Abandon
from sldb.resident.process_state import ProcessState
from sldb.resident.session import run_command


def load(reference: str) -> Callable[..., Any]:
    module, _, name = reference.partition(":")
    return getattr(importlib.import_module(module), name)


class Resident:
    """`hooks`: a module of the app with an optional `warm()` (run once, after the entry point
    is imported) and `before_command()` (the app's own per-command state, run before each)."""

    def __init__(self, entry: str, watch: list[str], idle: float, hooks: str | None = None):
        self.watch, self.idle, self.busy, self.stopping = watch, idle, False, False
        self.entry = load(entry)
        self.hooks = importlib.import_module(hooks) if hooks else None
        if hasattr(self.hooks, "warm"):
            self.hooks.warm()
        self.state, self.code = ProcessState(), fingerprint.take(watch)

    def serve(self, listener: socket.socket) -> None:
        """Commands until `idle` seconds pass without one, a command says stop, or SIGTERM
        (taken between commands; one arriving during a command ends the loop after it)."""
        listener.settimeout(self.idle)
        signal.signal(signal.SIGTERM, self._terminate)
        while not self.stopping:
            try:
                conn, _ = listener.accept()
            except (socket.timeout, SystemExit):
                return
            with conn:
                self.stopping = self.stopping or not self._one(conn)

    def _one(self, conn: socket.socket) -> bool:
        conn.settimeout(None)
        self.busy = True
        try:
            return self.handle(conn)
        finally:
            self.busy = False

    def _terminate(self, _signum: int, _frame: Any) -> None:
        self.stopping = True
        if not self.busy:
            raise SystemExit(0)

    def handle(self, conn: socket.socket) -> bool:
        """Run one request; False when the resident must exit after it."""
        try:
            header, fds = protocol.recv_request(conn)
        except (OSError, ValueError):
            return True
        stale = fingerprint.changed(self.code, self.watch)
        if protocol.send(conn, protocol.STALE if stale else protocol.RUNNING) and not stale:
            return self._run(conn, header, fds)
        protocol.close_all(fds)
        return not stale

    def _run(self, conn: socket.socket, header: dict, fds: list[int]) -> bool:
        self.state.restore()
        if hasattr(self.hooks, "before_command"):
            self.hooks.before_command()
        watcher = Abandon(conn)
        code = run_command(self.entry, header, fds)
        if watcher.stop():
            return False  # interrupted mid-command: its in-memory state is not trusted further
        protocol.send(conn, protocol.done(code))
        return True
