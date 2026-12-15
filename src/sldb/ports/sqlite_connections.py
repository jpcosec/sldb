"""This process's connections to SQLite files, one per thread (`sldb.ports.sqlite`).

The per-thread cache is bounded (`MAX_CONNECTIONS`, LRU): evicting a connection closes it, so
a long-lived process that opens many stores does not hold three descriptors (index, WAL and
SHM) per store forever. A connection in a transaction is never evicted; a holder of an
evicted `Database` reopens it on next use (`sqlite_database.Database._live`).
"""

from __future__ import annotations

import os
import threading
from collections import OrderedDict
from pathlib import Path

from sldb.ports.sqlite_database import Database, inode

_LOCAL = threading.local()
MAX_CONNECTIONS = 16


def database(path: Path, schema: str) -> Database:
    """This thread's connection to `path`. A file deleted or replaced since it was opened (a
    wiped cache) is opened again, unless a transaction on the old one is still running."""
    cache, key = _connections(), str(path)
    db = cache.get(key)
    if db is not None and (db.depth or db.inode == inode(path)):
        cache.move_to_end(key)
        return db
    if db is not None:
        db.close()
    db = cache[key] = Database(path, schema)
    _evict(cache, key)
    return db


def _evict(cache: OrderedDict[str, Database], keep: str) -> None:
    """Close the least recently used idle connections until the cache fits the cap."""
    while len(cache) > MAX_CONNECTIONS:
        victim = next((k for k, db in cache.items() if k != keep and not db.depth), None)
        if victim is None:
            return
        cache.pop(victim).close()


def forget(path: Path) -> None:
    """Close this thread's connection to `path` (before the file is deleted on purpose)."""
    db = _connections().pop(str(path), None)
    if db is not None:
        db.close()


def _connections() -> OrderedDict[str, Database]:
    pid = os.getpid()
    if getattr(_LOCAL, "pid", None) != pid:  # a forked child never shares its parent's connection
        _LOCAL.pid, _LOCAL.connections = pid, OrderedDict()
    return _LOCAL.connections
