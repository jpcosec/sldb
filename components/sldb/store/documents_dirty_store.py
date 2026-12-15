"""The dirty sets' rows in the SQLite index: `dirty_documents`/`dirty_namespaces`, sealed in
`meta.dirty_signature`. See `documents_dirty_persist` for the sealing and loading rules."""

from __future__ import annotations

from pathlib import Path

from sldb.store.io import index_db

Stored = tuple[str | None, list[tuple[str, str, str]], list[tuple[str, str]]]
EMPTY: Stored = (None, [], [])


def _existing_db(s_path: Path):
    """The index connection when the file is already there; None without creating one."""
    return index_db.db_of(s_path) if index_db.db_path_of(s_path).is_file() else None


def stored(s_path: Path) -> Stored:
    """(signature, document rows, namespace rows) as the index holds them now."""
    db = _existing_db(s_path)
    if db is None:
        return EMPTY
    row = db.one("SELECT value FROM meta WHERE key = 'dirty_signature'")
    docs = db.rows("SELECT model, namespace, name FROM dirty_documents ORDER BY 1, 2, 3")
    namespaces = db.rows("SELECT model, namespace FROM dirty_namespaces ORDER BY 1, 2")
    return (row[0] if row else None), docs, namespaces


def snapshot(s_path: Path) -> Stored:
    """What the tables hold, for a transaction to put back on rollback; never raises."""
    try:
        return stored(s_path)
    except Exception:
        return EMPTY


def _clear(db) -> None:
    db.write("DELETE FROM dirty_documents")
    db.write("DELETE FROM dirty_namespaces")
    db.write("DELETE FROM meta WHERE key = 'dirty_signature'")


def _fill(db, stored_rows: Stored) -> None:
    signature, docs, namespaces = stored_rows
    if signature is not None:
        db.write("INSERT INTO meta VALUES ('dirty_signature', ?)", (signature,))
    db.write_many("INSERT INTO dirty_documents VALUES (?, ?, ?)", docs)
    db.write_many("INSERT INTO dirty_namespaces VALUES (?, ?)", namespaces)


def _replace(s_path: Path, stored_rows: Stored, create: bool) -> None:
    """Write `stored_rows` whole into the tables, inside the index's own transaction."""
    db = index_db.db_of(s_path, create=True) if create else _existing_db(s_path)
    if db is None:
        return
    with db.transaction():
        _clear(db)
        _fill(db, stored_rows)


def restore(s_path: Path, stored_rows: Stored) -> None:
    """Put a `snapshot` back; silent on any failure (the sets are regenerable)."""
    try:
        _replace(s_path, stored_rows, create=False)
    except Exception:
        pass


def delete(s_path: Path) -> None:
    restore(s_path, EMPTY)


def replace(s_path: Path, stored_rows: Stored) -> None:
    """Write `stored_rows` whole, creating the index when needed."""
    _replace(s_path, stored_rows, create=True)
