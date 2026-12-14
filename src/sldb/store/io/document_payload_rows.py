"""One document's index row with its payload, read from the edges record in one lookup."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterable

from sldb.store.edge_index.cache_keys import edge_shard_version
from sldb.store.edge_index.node_ids import doc_node_id
from sldb.store.io.index_db import db_of, db_path_of


def document_payload(store_path: Path, model: str, name: str) -> tuple[str, str, int, int, dict[str, Any] | None] | None:
    """`(path, source_hash, mtime_ns, size, payload)` for `(model, name)` from SQLite in one lookup."""
    if not db_path_of(store_path).is_file():
        return None
    row = db_of(store_path).one(_payload_sql(), (Path(store_path).name, model, name))
    return None if row is None else _payload_of_row(row, model, name)


def _payload_sql() -> str:
    """One document's row joined with its edges record."""
    return (
        "SELECT d.path, d.source_hash, d.mtime_ns, d.size, r.data "
        "FROM documents d LEFT JOIN records r "
        "ON r.scope='' AND r.kind='edges' AND r.model=d.model AND r.name=d.name "
        "WHERE d.scope=? AND d.model=? AND d.name=?"
    )


def _payload_of_row(row: tuple, model: str, name: str) -> tuple[str, str, int, int, dict[str, Any] | None]:
    """`(path, source_hash, mtime_ns, size, payload)` of a `_payload_sql` row."""
    path, source_hash, mtime_ns, size, raw_edges = row
    return path, source_hash, mtime_ns, size, extract_node_payload(raw_edges, model, name, source_hash)


def document_payloads(store_path: Path, models: Iterable[str]) -> list[tuple[str, str, str, str, int, int, dict[str, Any] | None]]:
    """`(model, name, path, source_hash, mtime_ns, size, payload)` for all documents of `models` in one query."""
    model_list = list(models)
    if not model_list or not db_path_of(store_path).is_file():
        return []
    marks = ",".join("?" * len(model_list))
    rows = db_of(store_path).rows(_payloads_sql(marks), (Path(store_path).name, *model_list))
    return [(m, n, p, sh, mt, sz, extract_node_payload(raw, m, n, sh)) for m, n, p, sh, mt, sz, raw in rows]


def _payloads_sql(marks: str) -> str:
    """Every document of the `marks` models joined with its edges record."""
    return (
        "SELECT d.model, d.name, d.path, d.source_hash, d.mtime_ns, d.size, r.data "
        "FROM documents d LEFT JOIN records r "
        "ON r.scope='' AND r.kind='edges' AND r.model=d.model AND r.name=d.name "
        f"WHERE d.scope=? AND d.model IN ({marks}) ORDER BY d.path"
    )


def extract_node_payload(raw_edges: str | None, model: str, name: str, source_hash: str) -> dict[str, Any] | None:
    """The document node's payload in its edges shard, when the shard is current."""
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
