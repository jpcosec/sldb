"""The port to SQLite: the one place that opens a `sqlite3` database.

`database(path, schema)` hands out this process's connection to the file at `path` (one per
thread, in a bounded LRU cache that closes evicted connections), created with `schema` when
the file is new. `transaction()` is re-entrant: the
outermost block is one `BEGIN IMMEDIATE ... COMMIT` (or `ROLLBACK` when it raises); nested
blocks join it. A write outside any block is its own transaction. Nothing here knows nodes,
documents or stores: the tables are the caller's.
"""

from __future__ import annotations

from sldb.ports.sqlite_connections import database, forget
from sldb.ports.sqlite_database import Database

__all__ = ["Database", "database", "forget"]
