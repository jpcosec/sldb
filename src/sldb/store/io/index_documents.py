"""The document rows of the SQLite index (`sldb.store.io.index_db`) as more than records: the
file state each was indexed from (stale detection, `sldb.api.stores.stale_refresh`) and the
section level of the Merkle tree (`sldb.store.section_merkle`).

Las consultas filtradas (`document_queries`), el payload de cada documento
(`document_payload_rows`), las secciones (`index_sections`) y la caché de estados de
archivo (`cached_file_states`) viven en módulos propios; este reexporta sus nombres.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterable

from sldb.store.io.cached_file_states import FILE_STATES_CACHE_NAME, cached_file_states, record_cached_file_states
from sldb.store.io.document_payload_rows import document_payload, document_payloads, extract_node_payload
from sldb.store.io.document_queries import document_entry_rows, query_rows
from sldb.store.io.index_db import db_of, db_path_of
from sldb.store.io.index_sections import document_root, section_hashes, set_sections

__all__ = [
    "FILE_STATES_CACHE_NAME", "cached_file_states", "record_cached_file_states",
    "document_payload", "document_payloads", "extract_node_payload",
    "document_entry_rows", "query_rows", "document_root", "section_hashes", "set_sections",
    "document_states", "document_state", "document_rows", "set_file_states",
    "document_by_path", "tracked_rows", "contents",
]


def document_states(store_path: Path) -> list[tuple[str, str, str, str, int, int]]:
    """(model, name, path, source_hash, mtime_ns, size) of every tracked document of the store."""
    return db_of(store_path).rows("SELECT model, name, path, source_hash, mtime_ns, size FROM documents WHERE scope=?", (Path(store_path).name,))


def document_state(store_path: Path, model: str, name: str) -> tuple[str, str, int, int] | None:
    """(path, source_hash, mtime_ns, size) of one tracked document, or None when untracked."""
    if not db_path_of(store_path).is_file():
        return None
    row = db_of(store_path).one("SELECT path, source_hash, mtime_ns, size FROM documents WHERE scope=? AND model=? AND name=?", (Path(store_path).name, model, name))
    return None if row is None else (row[0], row[1], row[2], row[3])


def document_rows(store_path: Path) -> list[tuple[str, str, str, str, str, int, int]]:
    """(model, name, path, source_hash, content_hash, mtime_ns, size) of every tracked document
    of the store, by model and name: one query."""
    if not db_path_of(store_path).is_file():
        return []
    return db_of(store_path).rows("SELECT model, name, path, source_hash, content_hash, mtime_ns, size FROM documents WHERE scope=? ORDER BY model, name",
                                  (Path(store_path).name,))


def set_file_states(store_path: Path, states: Iterable[tuple[str, str, int, int]]) -> None:
    """Record (model, name, mtime_ns, size) for documents whose text was found unchanged.

    A write operation's tool (`stores update` saves fresh states itself); a read must not
    call this: it would rewrite `core/index.sqlite` for a change that is only the file's
    mtime (a fresh clone), and reading would write in `.sldb/`. The read path keeps the
    stat it verified in `cached_file_states` instead.
    """
    db = db_of(store_path, create=True)
    db.write_many("UPDATE documents SET mtime_ns=?, size=? WHERE scope=? AND model=? AND name=?",
                  [(m, s, Path(store_path).name, model, name) for model, name, m, s in states])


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
    db = db_of(store)
    docs = db.rows("SELECT scope, model, name, path, source_hash, content_hash, root_hash, data FROM documents ORDER BY 1, 2, 3")
    recs = db.rows("SELECT scope, kind, model, name, data FROM records ORDER BY 1, 2, 3, 4")
    out: dict[tuple[str, ...], Any] = {("documents", s, m, n): (p, a, b, r, json.loads(d)) for s, m, n, p, a, b, r, d in docs}
    out.update({("records", s, k, m, n): json.loads(d) for s, k, m, n, d in recs})
    return out
