"""Abrir la conexión SQLite del índice: pragmas, WAL y esquema, una sola vez por archivo."""

from __future__ import annotations

import sqlite3
import time
from pathlib import Path

BUSY_TIMEOUT_MS = 30_000


def _ensure_wal_once(conn: sqlite3.Connection) -> None:
    """Pone el journal en WAL si todavía no lo está; si ya está, no toca el archivo."""
    if conn.execute("PRAGMA journal_mode").fetchone()[0].lower() != "wal":
        conn.execute("PRAGMA journal_mode=WAL")


def ensure_wal(conn: sqlite3.Connection) -> None:
    """WAL is a property of the file, kept once set: only switch when it is not WAL yet. The switch
    needs the file to itself and SQLite does not always wait for it, so while another process
    is creating the same index it is retried for as long as the busy timeout."""
    deadline = time.monotonic() + BUSY_TIMEOUT_MS / 1000
    while True:
        try:
            _ensure_wal_once(conn)
            return
        except sqlite3.OperationalError as exc:
            if "locked" not in str(exc) or time.monotonic() > deadline:
                raise
            time.sleep(0.02)


def open_index_connection(path: Path, schema: str) -> sqlite3.Connection:
    """La conexión abierta al índice de `path`, con WAL, synchronous=NORMAL y el esquema aplicado."""
    if not path.parent.is_dir():  # opening an existing index (a read) must not touch the disk
        path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path), isolation_level=None, timeout=BUSY_TIMEOUT_MS / 1000)
    conn.execute(f"PRAGMA busy_timeout={BUSY_TIMEOUT_MS}")
    ensure_wal(conn)
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.executescript(schema)
    return conn
