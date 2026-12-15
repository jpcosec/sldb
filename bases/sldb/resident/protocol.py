"""Where a resident listens and what crosses its socket: re-export of the port."""

from __future__ import annotations

from sldb.ports.resident_protocol import (
    DONE,
    KEY_ENV,
    MAGIC,
    RUNNING,
    STALE,
    close_all,
    done,
    recv_done,
    recv_exact,
    recv_request,
    resident_key,
    send,
    send_request,
    socket_path,
)

__all__ = [
    "DONE", "KEY_ENV", "MAGIC", "RUNNING", "STALE", "close_all", "done", "recv_done",
    "recv_exact", "recv_request", "resident_key", "send", "send_request", "socket_path",
]
