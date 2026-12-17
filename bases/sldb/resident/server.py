"""The resident's loop: one command at a time, until idle, told to stop, or stale.

Commands are serialized here, so on one store they never overlap (their write lock serializes
them across processes the same way). Before each one the resident compares the code on disk
with what it loaded (`fingerprint`): if anything moved it answers STALE and exits, and the
client runs the command in process and starts a fresh resident. It checks the same way, on
every request and while idle, that the store it was started for is still the one at its path
(identity of the root and of `.sldb`): a store deleted or replaced at the same path (a reused
tmp path) must not be served by the resident an old store started. Each command opens its store
through `open_store`, which runs the SQLite index's lstat sweep, so a hand edit or another
process's write is seen; before each command the resident puts back the process state a
command may leave behind (`process_state`) and runs the app's `before_command()`.
"""

from __future__ import annotations

import importlib
import signal
import socket
from typing import Any, Callable

from sldb.resident import fingerprint
from sldb.resident.process_state import ProcessState
from sldb.resident.command_handling import handle_request
from sldb.resident.store_identity import store_identity


_STORE_POLL_SECONDS = 1.0  # how often an idle resident rechecks that its store is still there


def load(reference: str) -> Callable[..., Any]:
    module, _, name = reference.partition(":")
    return getattr(importlib.import_module(module), name)


class Resident:
    """`hooks`: a module of the app with an optional `warm()` (run once, after the entry point
    is imported) and `before_command()` (the app's own per-command state, run before each)."""

    def __init__(self, entry: str, watch: list[str], idle: float, hooks: str | None = None, root: str | None = None):
        self.watch, self.idle, self.busy, self.stopping = watch, idle, False, False
        self.root, self.store = root, store_identity(root)
        self.entry = load(entry)
        self.hooks = importlib.import_module(hooks) if hooks else None
        if hasattr(self.hooks, "warm"):
            self.hooks.warm()
        self.state, self.code = ProcessState(), fingerprint.take(watch)

    def serve(self, listener: socket.socket) -> None:
        """Commands until `idle` seconds pass without one, a command says stop, or SIGTERM
        (taken between commands; one arriving during a command ends the loop after it)."""
        step = min(self.idle, _STORE_POLL_SECONDS) if self.idle > 0 else _STORE_POLL_SECONDS
        listener.settimeout(step)
        signal.signal(signal.SIGTERM, self._terminate)
        waited = 0.0
        while not self.stopping:
            conn, waited, exit_now = self._accept(listener, step, waited)
            if exit_now:
                return
            if conn is not None:  # None: a poll that found nobody waiting
                self._attend(conn)

    def _attend(self, conn: socket.socket) -> None:
        with conn:
            self.stopping = self.stopping or not self._one(conn)

    def _accept(self, listener: socket.socket, step: float, waited: float) -> tuple[socket.socket | None, float, bool]:
        """La próxima conexión, el idle acumulado y si hay que salir (store cambiado, idle vencido o SIGTERM)."""
        try:
            conn, _ = listener.accept()
            return conn, 0.0, False
        except socket.timeout:
            if self._store_changed():
                return None, waited, True  # its store was deleted or replaced: nobody may be served from here
            waited += step
            return None, waited, waited >= self.idle
        except SystemExit:
            return None, waited, True

    def _store_changed(self) -> bool:
        return self.store is not None and store_identity(self.root) != self.store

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
        """Run one request; False when the resident must exit after it. Ver `command_handling.handle_request`."""
        return handle_request(self, conn)
