"""This process's connections to SQLite files, one per thread (`sldb.ports.sqlite`)."""

from __future__ import annotations

import os
import threading
from pathlib import Path

from sldb.ports.sqlite_database import Database, inode

_LOCAL = threading.local()


def database(path: Path, schema: str) -> Database:
    """This thread's connection to `path`. A file deleted or replaced since it was opened (a
    wiped cache) is opened again, unless a transaction on the old one is still running."""
    cache, key = _connections(), str(path)
    db = cache.get(key)
    if db is not None and (db.depth or db.inode == inode(path)):
        return db
    if db is not None:
        db.close()
    db = cache[key] = Database(path, schema)
    return db


def forget(path: Path) -> None:
    """Close this thread's connection to `path` (before the file is deleted on purpose)."""
    db = _connections().pop(str(path), None)
    if db is not None:
        db.close()


def _connections() -> dict[str, Database]:
    pid = os.getpid()
    if getattr(_LOCAL, "pid", None) != pid:  # a forked child never shares its parent's connection
        _LOCAL.pid, _LOCAL.connections = pid, {}
    return _LOCAL.connections
