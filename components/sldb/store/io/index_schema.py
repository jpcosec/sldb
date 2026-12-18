"""The SQLite index's schema and its database (`sldb.store.io.index_db` tells what it holds)."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from sldb.ports.sqlite import Database, database
from sldb.store.io.index_heal import checked, retire, unreadable
from sldb.store.io.foreign_writes import note_own

SCHEMA_VERSION = "1"
DB_NAME = "index.sqlite"

_SCHEMA = """
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS documents (
    scope TEXT NOT NULL, model TEXT NOT NULL, name TEXT NOT NULL,
    path TEXT NOT NULL, source_hash TEXT NOT NULL, content_hash TEXT NOT NULL,
    root_hash TEXT NOT NULL DEFAULT '', mtime_ns INTEGER NOT NULL DEFAULT 0, size INTEGER NOT NULL DEFAULT -1,
    data TEXT NOT NULL, rev INTEGER NOT NULL,
    PRIMARY KEY (scope, model, name));
CREATE INDEX IF NOT EXISTS documents_by_path ON documents (scope, path);
CREATE TABLE IF NOT EXISTS sections_hash (
    scope TEXT NOT NULL, model TEXT NOT NULL, name TEXT NOT NULL, ord INTEGER NOT NULL,
    heading TEXT NOT NULL, hash TEXT NOT NULL,
    PRIMARY KEY (scope, model, name, ord));
CREATE TABLE IF NOT EXISTS records (
    scope TEXT NOT NULL, kind TEXT NOT NULL, model TEXT NOT NULL, name TEXT NOT NULL,
    data TEXT NOT NULL, rev INTEGER NOT NULL,
    PRIMARY KEY (scope, kind, model, name));
CREATE TABLE IF NOT EXISTS derived (
    name TEXT PRIMARY KEY, generation INTEGER NOT NULL, payload TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS dirty_documents (
    model TEXT NOT NULL, namespace TEXT NOT NULL, name TEXT NOT NULL,
    PRIMARY KEY (model, namespace, name));
CREATE TABLE IF NOT EXISTS dirty_namespaces (
    model TEXT NOT NULL, namespace TEXT NOT NULL, PRIMARY KEY (model, namespace));
INSERT OR IGNORE INTO meta VALUES ('schema', '{version}');
INSERT OR IGNORE INTO meta VALUES ('identity', lower(hex(randomblob(8))));
INSERT OR IGNORE INTO meta VALUES ('generation', CAST((julianday('now') - 2440587.5) * 86400000000 AS INTEGER));
"""
SCHEMA = _SCHEMA.replace("{version}", SCHEMA_VERSION)


def db_path_of(store_path: Path) -> Path:
    """`<store>/core/index.sqlite`: inside the store directory, beside nothing versioned
    (`.sldb/core/` is ignored by git), so wiping `.sldb_cache/` does not take the index along."""
    return Path(store_path) / "core" / DB_NAME


def db_of(store_path: Path, create: bool = False) -> Database:
    return open_index(db_path_of(store_path), create)


def open_index(db_path: Path, create: bool = False) -> Database:
    """The index at `db_path`; for a reader (`create` false), an empty one in memory, never a
    file, when its store directory does not exist: asking about a store that is not there
    must not create one. A writer creates it."""
    if not create and not db_path.parent.parent.is_dir():
        return Database(Path(":memory:"), SCHEMA)
    try:
        db = database(db_path, SCHEMA)
    except sqlite3.DatabaseError as exc:
        if not unreadable(exc) or not db_path.is_file():
            raise
        retire(db_path, str(exc))
        db = database(db_path, SCHEMA)
    return db if getattr(db, "schema_checked", False) else checked(db_path, db, SCHEMA, SCHEMA_VERSION)


def next_rev(db: Database) -> int:
    """The generation this write stamps; called inside the write's transaction."""
    db.write("UPDATE meta SET value = CAST(value AS INTEGER) + 1 WHERE key = 'generation'")
    stamped = int(db.one("SELECT value FROM meta WHERE key = 'generation'")[0])
    note_own(str(db.path), stamped)
    return stamped


def generation(store_path: Path) -> int:
    """Moves on every committed write to this store's index, whoever made it."""
    row = db_of(store_path).one("SELECT value FROM meta WHERE key = 'generation'")
    return int(row[0]) if row else 0


def identity(store_path: Path) -> str:
    """Names this index's contents: new with the database and on every rebuild (`drop_store`),
    so what a cache outside the store derived from it is not reused against another."""
    row = db_of(store_path).one("SELECT value FROM meta WHERE key = 'identity'")
    return row[0] if row else ""
