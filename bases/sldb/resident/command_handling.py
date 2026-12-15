"""Cómo atiende el residente un comando: si está stale se niega, si no lo corre y responde."""

from __future__ import annotations

import socket
from typing import Any

from sldb.resident import fingerprint, protocol
from sldb.resident.abandon import Abandon
from sldb.resident.session import run_command


def run_on_resident(resident: Any, conn: socket.socket, header: dict, fds: list[int]) -> bool:
    """Corre un comando ya aceptado: restaura el estado, avisa a la app y responde; False si se interrumpió."""
    resident.state.restore()
    if hasattr(resident.hooks, "before_command"):
        resident.hooks.before_command()
    watcher = Abandon(conn)
    code = run_command(resident.entry, header, fds)
    if watcher.stop():
        return False  # interrupted mid-command: its in-memory state is not trusted further
    protocol.send(conn, protocol.done(code))
    return True


def handle_request(resident: Any, conn: socket.socket) -> bool:
    """Run one request; False when the resident must exit after it."""
    try:
        header, fds = protocol.recv_request(conn)
    except (OSError, ValueError):
        return True
    stale = resident._store_changed() or fingerprint.changed(resident.code, resident.watch)
    if protocol.send(conn, protocol.STALE if stale else protocol.RUNNING) and not stale:
        return run_on_resident(resident, conn, header, fds)
    protocol.close_all(fds)
    return not stale
