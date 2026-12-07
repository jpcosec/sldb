"""Reading and writing one row of the SQLite index (`sldb.store.io.index_db`)."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from sldb.ports.sqlite import Database
from sldb.store.io.index_key import Key
from sldb.store.io.index_schema import next_rev, open_index


def _db(key: Key, create: bool = False) -> Database:
    return open_index(key.db_path, create)


def read(key: Key) -> tuple[int, dict[str, Any]] | None:
    """(rev, data) of a record, or None."""
    db = _db(key)
    if key.kind == "documents":
        row = db.one("SELECT rev, data FROM documents WHERE scope=? AND model=? AND name=?", (key.scope, key.model, key.name))
    else:
        row = db.one("SELECT rev, data FROM records WHERE scope=? AND kind=? AND model=? AND name=?", (key.scope, key.kind, key.model, key.name))
    return None if row is None else (row[0], json.loads(row[1]))


def rev_of(key: Key) -> int | None:
    db = _db(key)
    table = "documents WHERE scope=? AND model=? AND name=?" if key.kind == "documents" else "records WHERE scope=? AND kind=? AND model=? AND name=?"
    params = (key.scope, key.model, key.name) if key.kind == "documents" else (key.scope, key.kind, key.model, key.name)
    row = db.one(f"SELECT rev FROM {table}", params)
    return None if row is None else row[0]


def write(key: Key, data: dict[str, Any], file_state: tuple[int, int] | None = None) -> int:
    """Insert or replace a record; returns the rev it got. A document row also records the
    file state it was indexed from (`file_state`: mtime_ns, size) when the caller knows it."""
    db = _db(key, create=True)
    with db.transaction():
        rev = next_rev(db)
        text = json.dumps(data, sort_keys=True, ensure_ascii=False)
        if key.kind == "documents":
            _write_document(db, key, data, text, rev, file_state)
        else:
            db.write("INSERT OR REPLACE INTO records VALUES (?,?,?,?,?,?)", (key.scope, key.kind, key.model, key.name, text, rev))
    return rev


def file_state(path: Path) -> tuple[int, int]:
    """(mtime_ns, size) of a file just hashed, from `lstat` (a symlink is not followed); (0, -1)
    when it is missing. Taken after the write that produced the hashed text, so an edit made
    later moves it; an edit made by someone else between that write and this stat, inside the
    same nanosecond tick and keeping the size, is the one case it cannot see."""
    try:
        st = os.lstat(path)
    except OSError:
        return (0, -1)
    return (st.st_mtime_ns, st.st_size)


def _write_document(db: Database, key: Key, data: dict[str, Any], text: str, rev: int, file_state: tuple[int, int] | None) -> None:
    if file_state is None:
        prior = db.one("SELECT source_hash, mtime_ns, size FROM documents WHERE scope=? AND model=? AND name=?", (key.scope, key.model, key.name))
        same = prior is not None and prior[0] == data.get("source_hash", "") and prior[2] >= 0
        file_state = (prior[1], prior[2]) if same else _state_of(key, data)
    kept = db.one("SELECT root_hash FROM documents WHERE scope=? AND model=? AND name=? AND source_hash=?",
                  (key.scope, key.model, key.name, data.get("source_hash", "")))
    db.write("INSERT OR REPLACE INTO documents (scope, model, name, path, source_hash, content_hash, root_hash, mtime_ns, size, data, rev) "
             "VALUES (?,?,?,?,?,?,?,?,?,?,?)",
             (key.scope, key.model, key.name, data.get("path", ""), data.get("source_hash", ""), data.get("content_hash", ""),
              kept[0] if kept else "", file_state[0], file_state[1], text, rev))


def _state_of(key: Key, data: dict[str, Any]) -> tuple[int, int]:
    """The state of the file a document row was just hashed from, when the row has a hash."""
    if not data.get("source_hash") or not data.get("path"):
        return (0, -1)
    path = Path(data["path"])
    return file_state(path if path.is_absolute() else key.db_path.parent.parent.parent / path)


def delete(key: Key) -> None:
    db = _db(key, create=True)
    with db.transaction():
        next_rev(db)
        if key.kind == "documents":
            db.write("DELETE FROM documents WHERE scope=? AND model=? AND name=?", (key.scope, key.model, key.name))
            db.write("DELETE FROM sections_hash WHERE scope=? AND model=? AND name=?", (key.scope, key.model, key.name))
        else:
            db.write("DELETE FROM records WHERE scope=? AND kind=? AND model=? AND name=?", (key.scope, key.kind, key.model, key.name))
