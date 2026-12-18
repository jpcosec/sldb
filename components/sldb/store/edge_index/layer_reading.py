"""What a `store_layer.StoreLayer` reads of its store's index: its edges records by rev (data
only for the ones asked for), its document rows, and from both the stale documents and the
facts `live_stale` checks, as `shard_reading` and `live_stale.live_facts` derive them."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.store import documents_dirty
from sldb.store.edge_index.cache_keys import edge_shard_version
from sldb.store.edge_index.live_facts import doc_fact
from sldb.store.io import index_db
from sldb.store.io.index_documents import document_rows
from sldb.store.io.shard_cache import cached
from sldb.store.layout import edges_model_shard_path, edges_shard_path, edges_store_shard_path, project_root
from sldb.store.models import DocEdges, EdgeContribution, ModelEdges
from sldb.store.edge_index.shard_ids import with_current_ids

KINDS = ("edges_store", "edges_model", "edges")
_TYPES = {"edges_store": EdgeContribution, "edges_model": ModelEdges, "edges": DocEdges}
#: More records to parse than this and they are read in one query instead of one each.
_BULK = 16

#: model -> [(name, path, source_hash, content_hash, mtime_ns, size)] by name.
DocumentsState = dict[str, list[tuple[str, str, str, str, int, int]]]


class LayerRows:
    """The store's edges records as one query listed them: (kind, model, name) -> rev."""

    def __init__(self, store_path: Path) -> None:
        self.store_path = store_path
        self.key = index_db.key_of(edges_store_shard_path(store_path))
        self.revs = index_db.revisions(self.key, KINDS) if self.key.db_path.is_file() else {}
        self.missing = 0
        self._bulk: dict[tuple[str, str, str], tuple[int, dict[str, Any]]] | None = None

    def wanted(self, models: list[str]) -> list[tuple[tuple[str, str, str], int]]:
        """(key, rev) of every record a reader of the store composes, in its order: the store's,
        then per registered model (`models`, sorted) its own and its documents' by name."""
        docs: dict[str, list[str]] = {}
        for kind, model, name in self.revs:
            if kind == "edges":
                docs.setdefault(model, []).append(name)
        keys = [("edges_store", "", "")]
        for model in models:
            keys += [("edges_model", model, "")] + [("edges", model, name) for name in sorted(docs.get(model, []))]
        return [(k, self.revs[k]) for k in keys if k in self.revs]

    def shard(self, key: tuple[str, str, str], rev: int) -> EdgeContribution:
        """The record at `key`, parsed once per rev (`shard_cache`); read with every other one in
        one query once more than a few are asked for."""
        self.missing += 1
        found = self._read(key)
        if found is None:  # deleted since it was listed: read as empty
            return _TYPES[key[0]]() if key[0] != "edges" else DocEdges(doc_name=key[2], model_name=key[1])
        return with_current_ids(cached(str(self._path(key)), found[0], found[1], _TYPES[key[0]]))

    def _read(self, key: tuple[str, str, str]) -> tuple[int, dict[str, Any]] | None:
        if self._bulk is None and self.missing > _BULK:
            self._bulk = {(k, m, n): (r, d) for k, m, n, r, d in index_db.records_in(self.key, KINDS)}
        if self._bulk is not None:
            return self._bulk.get(key)
        return index_db.read(index_db.Key(self.key.db_path, self.key.scope, *key))

    def _path(self, key: tuple[str, str, str]) -> Path:
        kind, model, name = key
        if kind == "edges_store":
            return edges_store_shard_path(self.store_path)
        return edges_model_shard_path(self.store_path, model) if kind == "edges_model" else edges_shard_path(self.store_path, model, name)


def documents_state(store_path: Path) -> DocumentsState:
    """The store's document rows, by model."""
    state: DocumentsState = {}
    for model, *row in document_rows(store_path):
        state.setdefault(model, []).append(tuple(row))
    return state


#: model -> its documents' shards, by name.
DocShards = dict[str, list[DocEdges]]


def stale_of(store_path: Path, models: list[str], docs: DocShards, state: DocumentsState, mark: bool = True) -> list[str]:
    """`shard_reading._stale_documents` for every model of `models`, in that order: documents
    whose shard is missing, built from other hashes or under another EDGE_INDEX_VERSION; each
    enters the dirty set when `mark` (the calling store's layer). A linked store is only read:
    marking persists into its index, a write transaction that blocked its own writers."""
    root, version, stale = project_root(store_path), edge_shard_version(), []
    for model in models:
        shards = {s.doc_name: (s.source_hash, s.content_hash, s.edges_version) for s in docs.get(model, [])}
        moved = [(name, path) for name, path, source, content, *_ in state.get(model, []) if shards.get(name) != (source, content, version)]
        names = [name for name, path in moved if name in shards or (root / path).exists()]
        for name in names if mark else []:
            documents_dirty.mark(store_path, model, name)
        stale += [f"{model}:{name}" for name in names]
    return stale


def live_facts_of(models: tuple[tuple[str, str], ...], docs: DocShards, state: DocumentsState) -> list[dict[str, Any]]:
    """`live_stale.live_facts`, from the records the layer already holds."""
    facts = []
    for model, model_ref in models:
        rows = {name: (path, (source, mtime, size)) for name, path, source, _, mtime, size in state.get(model, [])}
        shards = [s for s in docs.get(model, []) if s.doc_name in rows]
        facts.append({"model": model, "model_ref": model_ref, "docs": [doc_fact(model, s, rows[s.doc_name][0], rows[s.doc_name][1]) for s in shards]})
    return facts
