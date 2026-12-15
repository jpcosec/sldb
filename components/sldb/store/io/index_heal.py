"""Self-healing open of the derived index: an unreadable `.sldb/core/index.sqlite` is
moved aside and rebuilt, never trusted and never fatal (docs/architecture/derived-store-boundary.md).

The Markdown and `.sldb/store.yaml` are the truth, so a damaged index (garbage bytes, a
matching header over a broken page, a truncated file) costs a rebuild: `checked` is called
once per connection by `index_schema.open_index`, reports the damage through
`PRAGMA quick_check` or the `DatabaseError` the open raises, retires the file and its WAL
sidecars to `index.sqlite.corrupt-<stamp>` beside it, warns on stderr, and opens a fresh
empty index, which `index_build.ensure_index` then rebuilds from the sources before the
operation that opened the store runs. A `DatabaseError` that is neither damage nor a
non-database file, and any damage inside a running transaction, are not healed here.
"""

from __future__ import annotations

import os
import sqlite3
import sys
import time
from pathlib import Path

from sldb.ports.sqlite import database, forget


def unreadable(exc: sqlite3.DatabaseError) -> bool:
    """Whether `exc` says the file is not a readable database (malformed, or not one at all)."""
    message = str(exc).lower()
    return "malformed" in message or "not a database" in message


def quick_check_problem(db) -> str | None:
    """`PRAGMA quick_check`'s verdict on `db`: None when it answers `ok`, else its findings."""
    rows = db.rows("PRAGMA quick_check")
    return None if rows == [("ok",)] else "; ".join(str(row[0]) for row in rows[:5])


def checked(db_path: Path, db, schema: str, version: str):
    """`db` proven readable and current, once per connection: a damaged index is retired
    and reopened empty; one from another schema version is dropped the same way (never
    migrated), so the store reads as not built and is built again from its sources."""
    db, row = _read_stamp(db_path, db, schema)
    if row is not None and row[0] != version and not db.in_transaction:
        db = _drop_and_reopen(db_path, schema)
    db.schema_checked = True
    return db


def retire(db_path: Path, reason: str) -> None:
    """Move the damaged index (and its WAL sidecars) aside to `index.sqlite.corrupt-<stamp>`,
    warning on stderr; the next open finds no file and creates a fresh, empty index."""
    forget(db_path)
    moved = _move_aside(db_path)
    if moved is not None:
        print(f"sldb: derived index {db_path} is unreadable ({reason}); moved aside to {moved} "
              "and rebuilt from store.yaml and the Markdown", file=sys.stderr)


def _read_stamp(db_path: Path, db, schema: str):
    try:
        problem = None if db.in_transaction else quick_check_problem(db)
        if problem is None:
            return db, db.one("SELECT value FROM meta WHERE key = 'schema'")
    except sqlite3.DatabaseError as exc:
        if not unreadable(exc):
            raise
        problem = str(exc)
    return _reopen_after_retire(db_path, problem, schema)


def _reopen_after_retire(db_path: Path, reason: str, schema: str):
    retire(db_path, reason)
    db = database(db_path, schema)
    return db, db.one("SELECT value FROM meta WHERE key = 'schema'")


def _drop_and_reopen(db_path: Path, schema: str):
    forget(db_path)
    for path in (db_path, db_path.with_name(db_path.name + "-wal"), db_path.with_name(db_path.name + "-shm")):
        path.unlink(missing_ok=True)
    return database(db_path, schema)


def _move_aside(db_path: Path) -> Path | None:
    """The name the damaged index keeps beside the new one, or None when another process
    already retired the file (the fresh index it left is the one to open)."""
    if not db_path.is_file():
        return None
    suffix = f".corrupt-{time.time_ns()}-{os.getpid()}"
    backup = db_path.with_name(db_path.name + suffix)
    try:
        db_path.rename(backup)
    except FileNotFoundError:
        return None
    _move_sidecars(db_path, suffix)
    return backup


def _move_sidecars(db_path: Path, suffix: str) -> None:
    for name in (db_path.name + "-wal", db_path.name + "-shm"):
        sidecar = db_path.with_name(name)
        if sidecar.is_file():
            sidecar.rename(sidecar.with_name(name + suffix))
