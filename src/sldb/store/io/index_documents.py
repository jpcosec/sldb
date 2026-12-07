"""The document rows of the SQLite index (`sldb.store.io.index_db`) as more than records: the
file state each was indexed from (stale detection, `sldb.api.stores.stale_refresh`) and the
section level of the Merkle tree (`sldb.store.section_merkle`)."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Iterable

from sldb.store.io.index_db import db_of, db_path_of



def document_states(store_path: Path) -> list[tuple[str, str, str, str, int, int]]:
    """(model, name, path, source_hash, mtime_ns, size) of every tracked document of the store."""
    return db_of(store_path).rows("SELECT model, name, path, source_hash, mtime_ns, size FROM documents WHERE scope=?", (Path(store_path).name,))


def document_rows(store_path: Path) -> list[tuple[str, str, str, str, str, int, int]]:
    """(model, name, path, source_hash, content_hash, mtime_ns, size) of every tracked document
    of the store, by model and name: one query."""
    if not db_path_of(store_path).is_file():
        return []
    return db_of(store_path).rows("SELECT model, name, path, source_hash, content_hash, mtime_ns, size FROM documents WHERE scope=? ORDER BY model, name",
                                  (Path(store_path).name,))


def set_file_states(store_path: Path, states: Iterable[tuple[str, str, int, int]]) -> None:
    """Record (model, name, mtime_ns, size) for documents whose text was found unchanged."""
    db = db_of(store_path, create=True)
    db.write_many("UPDATE documents SET mtime_ns=?, size=? WHERE scope=? AND model=? AND name=?",
                  [(m, s, Path(store_path).name, model, name) for model, name, m, s in states])


def set_sections(store_path: Path, model: str, name: str, root_hash: str, sections: list[tuple[str, str]]) -> None:
    """Replace one document's section hashes and its root: the only rows its write touches."""
    db, scope = db_of(store_path, create=True), Path(store_path).name
    with db.transaction():
        db.write("DELETE FROM sections_hash WHERE scope=? AND model=? AND name=?", (scope, model, name))
        db.write_many("INSERT INTO sections_hash VALUES (?,?,?,?,?,?)", [(scope, model, name, i, h, d) for i, (h, d) in enumerate(sections)])
        db.write("UPDATE documents SET root_hash=? WHERE scope=? AND model=? AND name=?", (root_hash, scope, model, name))


def document_root(store_path: Path, model: str, name: str) -> str | None:
    """The document's hash over its sections (`sldb.store.section_merkle`); '' before its sections are indexed."""
    row = db_of(store_path).one("SELECT root_hash FROM documents WHERE scope=? AND model=? AND name=?", (Path(store_path).name, model, name))
    return None if row is None else row[0]


def section_hashes(store_path: Path, model: str, name: str) -> list[tuple[str, str]]:
    rows = db_of(store_path).rows("SELECT heading, hash FROM sections_hash WHERE scope=? AND model=? AND name=? ORDER BY ord",
                                  (Path(store_path).name, model, name))
    return [(h, d) for h, d in rows]


def document_by_path(store_path: Path, rel_path: str) -> tuple[str, str] | None:
    row = db_of(store_path).one("SELECT model, name FROM documents WHERE scope=? AND path=?", (Path(store_path).name, rel_path))
    return None if row is None else (row[0], row[1])


def tracked_rows(store: Path) -> list[tuple[str, str, str]]:
    """(model, name, path) of every document row of this store, by model and name: one query."""
    if not db_path_of(store).is_file():
        return []
    return db_of(store).rows("SELECT model, name, path FROM documents WHERE scope=? ORDER BY model, name", (Path(store).name,))


def contents(store: Path) -> dict[tuple[str, ...], Any]:
    """Everything the index holds for `store` and its cache, without bookkeeping (revisions,
    file stats): what "the index did not change" compares, since the database file's bytes
    move on any read that checkpoints. Keys are `(table, scope, kind|model, model|name, name?)`."""
    import json

    db = db_of(store)
    docs = db.rows("SELECT scope, model, name, path, source_hash, content_hash, root_hash, data FROM documents ORDER BY 1, 2, 3")
    recs = db.rows("SELECT scope, kind, model, name, data FROM records ORDER BY 1, 2, 3, 4")
    out: dict[tuple[str, ...], Any] = {("documents", s, m, n): (p, a, b, r, json.loads(d)) for s, m, n, p, a, b, r, d in docs}
    out.update({("records", s, k, m, n): json.loads(d) for s, k, m, n, d in recs})
    return out
