"""The rows of the SQLite index under one (kind, model), as a shard directory listed them."""

from __future__ import annotations

import json
from typing import Any

from sldb.store.io.index_key import Key
from sldb.store.io.index_rows import _db


def names(key: Key) -> list[str]:
    """The names under (kind, model) of `key`, sorted: what a shard directory listed."""
    db = _db(key)
    if key.kind in ("documents", "documents_dir"):
        rows = db.rows("SELECT name FROM documents WHERE scope=? AND model=? ORDER BY name", (key.scope, key.model))
    else:
        rows = db.rows("SELECT name FROM records WHERE scope=? AND kind=? AND model=? ORDER BY name", (key.scope, key.kind, key.model))
    return [r[0] for r in rows]


def records_of(key: Key) -> list[tuple[str, int, dict[str, Any]]]:
    """(name, rev, data) of every record under (kind, model) of `key`, by name: one query."""
    db = _db(key)
    if key.kind in ("documents", "documents_dir"):
        rows = db.rows("SELECT name, rev, data FROM documents WHERE scope=? AND model=? ORDER BY name", (key.scope, key.model))
    else:
        rows = db.rows("SELECT name, rev, data FROM records WHERE scope=? AND kind=? AND model=? ORDER BY name", (key.scope, key.kind, key.model))
    return [(n, r, json.loads(d)) for n, r, d in rows]


def models_of_kind(key: Key) -> list[str]:
    """The model names that hold at least one record of `key.kind`."""
    rows = _db(key).rows("SELECT DISTINCT model FROM records WHERE scope=? AND kind=? ORDER BY model", (key.scope, key.kind))
    return [r[0] for r in rows]


def revisions(key: Key, kinds: tuple[str, ...]) -> dict[tuple[str, str, str], int]:
    """(kind, model, name) -> rev of every record of `kinds` in the scope of `key`: one query, no
    data, so a reader that keeps parsed records by rev loads only the rows that moved."""
    marks = ",".join("?" * len(kinds))
    rows = _db(key).rows(f"SELECT kind, model, name, rev FROM records WHERE scope=? AND kind IN ({marks})", (key.scope, *kinds))
    return {(k, m, n): r for k, m, n, r in rows}


def records_in(key: Key, kinds: tuple[str, ...]) -> list[tuple[str, str, str, int, dict[str, Any]]]:
    """(kind, model, name, rev, data) of every record of `kinds` in the scope of `key`: one query."""
    marks = ",".join("?" * len(kinds))
    rows = _db(key).rows(f"SELECT kind, model, name, rev, data FROM records WHERE scope=? AND kind IN ({marks})", (key.scope, *kinds))
    return [(k, m, n, r, json.loads(d)) for k, m, n, r, d in rows]
