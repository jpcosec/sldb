"""The document rows of the SQLite index (`sldb.store.io.index_db`) as more than records: the
file state each was indexed from (stale detection, `sldb.api.stores.stale_refresh`) and the
section level of the Merkle tree (`sldb.store.section_merkle`)."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Iterable

from sldb.store.edge_index.cache_keys import edge_shard_version
from sldb.store.edge_index.node_ids import doc_node_id
from sldb.store.io.index_db import db_of, db_path_of
from sldb.store.layout import cache_dir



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


FILE_STATES_CACHE_NAME = "file_states.json"


def cached_file_states(store_path: Path) -> dict[tuple[str, str], tuple[int, int, str]]:
    """{(model, name): (mtime_ns, size, source_hash)} a read verified unchanged, kept outside
    the store in `.sldb_cache/file_states.json`.

    The stat a document's text was last hashed at when that stat is newer than the index's:
    a fresh clone keeps the content and moves every mtime, so the index row is stale by
    stat alone. Recording the verified stat here (keyed by the `source_hash` it was
    verified against, so a reindexed document never trusts another document's entry) lets
    the next read skip rehashing without writing to `.sldb/`. Missing or corrupt reads as
    empty: every such document is hashed again, as if the cache had never been written.
    """
    try:
        data = json.loads((cache_dir(store_path) / FILE_STATES_CACHE_NAME).read_text(encoding="utf-8"))
        entries = data["entries"]
    except (OSError, ValueError, KeyError, TypeError):
        return {}
    if not isinstance(entries, dict):
        return {}
    out: dict[tuple[str, str], tuple[int, int, str]] = {}
    for key, value in entries.items():
        try:
            model, name = str(key).split("/", 1)
            mtime_ns, size, source_hash = value
            out[(model, name)] = (int(mtime_ns), int(size), str(source_hash))
        except (ValueError, TypeError):
            continue
    return out


def record_cached_file_states(store_path: Path, states: Iterable[tuple[str, str, int, int, str]]) -> None:
    """Merge (model, name, mtime_ns, size, source_hash) into the `.sldb_cache` file-states
    cache, atomically (tmp + `os.replace`). Best effort: a read that cannot keep its
    verified stats simply rehashes next time, so any failure is silent."""
    try:
        entries = {f"{model}/{name}": [mtime_ns, size, source_hash]
                   for (model, name), (mtime_ns, size, source_hash) in cached_file_states(store_path).items()}
        entries.update({f"{model}/{name}": [mtime_ns, size, source_hash] for model, name, mtime_ns, size, source_hash in states})
        path = cache_dir(store_path) / FILE_STATES_CACHE_NAME
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(f"{FILE_STATES_CACHE_NAME}.{os.getpid()}.tmp")
        tmp.write_text(json.dumps({"version": 1, "entries": entries}, sort_keys=True), encoding="utf-8")
        os.replace(tmp, path)
    except OSError:
        pass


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


def _prefix_upper(prefix: str) -> str:
    return prefix[:-1] + chr(ord(prefix[-1]) + 1)


def query_rows(
    store_path: Path,
    *,
    models: Iterable[str] | None = None,
    path_prefix: str | None = None,
    name_prefix: str | None = None,
    exact_name: str | None = None,
    exact_path: str | None = None,
    name_or_path: str | None = None,
) -> list[tuple[str, str, str]]:
    """Filtered `(model, name, path)` rows from SQLite using `documents` keys and `documents_by_path`."""
    if not db_path_of(store_path).is_file():
        return []
    clauses, params = ["scope=?"], [Path(store_path).name]
    if models is not None:
        model_list = list(models)
        if not model_list:
            return []
        clauses.append(f"model IN ({','.join('?' * len(model_list))})")
        params.extend(model_list)
    if exact_path is not None:
        clauses.append("path=?")
        params.append(exact_path)
    elif path_prefix:
        clauses.extend(["path>=?", "path<?"])
        params.extend([path_prefix, _prefix_upper(path_prefix)])
    if name_or_path is not None:
        clauses.append("(name=? OR path=?)")
        params.extend([name_or_path, name_or_path])
    elif exact_name is not None:
        clauses.append("name=?")
        params.append(exact_name)
    elif name_prefix:
        clauses.extend(["name>=?", "name<?"])
        params.extend([name_prefix, _prefix_upper(name_prefix)])
    sql = f"SELECT model, name, path FROM documents WHERE {' AND '.join(clauses)} ORDER BY path"
    return db_of(store_path).rows(sql, tuple(params))


def document_entry_rows(store_path: Path) -> list[tuple[str, str, str, str, int, int]]:
    """`(model, name, path, source_hash, mtime_ns, size)` of every tracked document in one query."""
    if not db_path_of(store_path).is_file():
        return []
    sql = "SELECT model, name, path, source_hash, mtime_ns, size FROM documents WHERE scope=? ORDER BY model, name"
    return db_of(store_path).rows(sql, (Path(store_path).name,))


def _extract_node_payload(raw_edges: str | None, model: str, name: str, source_hash: str) -> dict[str, Any] | None:
    if not raw_edges:
        return None
    shard = json.loads(raw_edges)
    if shard.get("source_hash") != source_hash or shard.get("edges_version") != edge_shard_version():
        return None
    target_id = doc_node_id(f"{model}:{name}")
    for node in shard.get("nodes") or ():
        if node.get("id") == target_id:
            return dict(node.get("payload") or {})
    return None


def document_payload(store_path: Path, model: str, name: str) -> tuple[str, str, int, int, dict[str, Any] | None] | None:
    """`(path, source_hash, mtime_ns, size, payload)` for `(model, name)` from SQLite in one lookup."""
    if not db_path_of(store_path).is_file():
        return None
    sql = (
        "SELECT d.path, d.source_hash, d.mtime_ns, d.size, r.data "
        "FROM documents d LEFT JOIN records r "
        "ON r.scope='' AND r.kind='edges' AND r.model=d.model AND r.name=d.name "
        "WHERE d.scope=? AND d.model=? AND d.name=?"
    )
    row = db_of(store_path).one(sql, (Path(store_path).name, model, name))
    if row is None:
        return None
    path, source_hash, mtime_ns, size, raw_edges = row
    return path, source_hash, mtime_ns, size, _extract_node_payload(raw_edges, model, name, source_hash)


def document_payloads(store_path: Path, models: Iterable[str]) -> list[tuple[str, str, str, str, int, int, dict[str, Any] | None]]:
    """`(model, name, path, source_hash, mtime_ns, size, payload)` for all documents of `models` in one query."""
    model_list = list(models)
    if not model_list or not db_path_of(store_path).is_file():
        return []
    marks = ",".join("?" * len(model_list))
    sql = (
        "SELECT d.model, d.name, d.path, d.source_hash, d.mtime_ns, d.size, r.data "
        "FROM documents d LEFT JOIN records r "
        "ON r.scope='' AND r.kind='edges' AND r.model=d.model AND r.name=d.name "
        f"WHERE d.scope=? AND d.model IN ({marks}) ORDER BY d.path"
    )
    rows = db_of(store_path).rows(sql, (Path(store_path).name, *model_list))
    return [(m, n, p, sh, mt, sz, _extract_node_payload(raw, m, n, sh)) for m, n, p, sh, mt, sz, raw in rows]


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
