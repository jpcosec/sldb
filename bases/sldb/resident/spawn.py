"""Start a resident for a socket, detached: re-export of the port."""

from __future__ import annotations

from sldb.ports.resident_spawn import DEFAULT_IDLE_SECONDS, IDLE_ENV, command, start

__all__ = ["DEFAULT_IDLE_SECONDS", "IDLE_ENV", "command", "start"]
