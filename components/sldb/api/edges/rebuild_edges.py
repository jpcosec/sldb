"""Bring a store's edge index current."""

from __future__ import annotations

from pathlib import Path

from sldb.schema.model_registry.model_reference import resolve_model_ref
from sldb.api.edges.edge_reading import model_type_of
from sldb.api.stores.open_store import open_store
from sldb.core.exceptions import SLDBStoreError
from sldb.store.edge_index.compose import compose_edge_index
from sldb.store.edge_index.edge_rebuild_report import EdgeRebuildReport
from sldb.store.edge_rebuild import rebuild_edges_indexes
from sldb.store.io import store_lock
from sldb.store.section_rebuild import rebuild_sections_indexes
from sldb.store.semantic import rebuild_semantic_indexes


def mark_document_stale(store: str | Path | None, model_name: str, doc_name: str | None = None) -> str:
    """Leave a tracked document stale, without a node, by deleting its edges shard.

    The document stays tracked and its file untouched: until the edges are rebuilt
    (`rebuild_edges`) it appears in the composed index's `stale` and contributes
    no node or edges. For a caller that needs that state (a test or a repair)
    without reaching into `sldb.store.io` for the shard's virtual path.

    Args:
        store: The store (path, alias, or None to discover it).
        model_name: The document's model, or the export id `Model:name`.
        doc_name: The document's name; omit it when `model_name` is the export id.

    Returns:
        The document's export id, `Model:name`.

    Raises:
        SLDBStoreError: When neither a model and a name nor an export id is given.
    """
    model_name, doc_name = _stale_target(model_name, doc_name)
    from sldb.store.io.shards import delete_shard
    from sldb.store.layout import edges_shard_path

    location = open_store(store, mode="readonly")
    with store_lock(location.store_path):
        delete_shard(edges_shard_path(location.store_path, model_name, doc_name))
    return f"{model_name}:{doc_name}"


def rebuild_edges(store: str | Path | None, pythonpath: str | None = None, wait: bool = False) -> EdgeRebuildReport:
    """Rebuild what moved in the edge index (after the semantic and sections indexes it reads).

    Only shards whose document `source_hash` moved are rewritten; on a current store this writes
    nothing. When the index reports stale documents (a shard deleted by hand, a store that
    predates the index) every shard is compared instead of trusting the caches. It reads the hashes the store has recorded: for files edited outside sldb, run
    `update_store_indexes` instead (it rehashes, then rebuilds this index too).

    Args:
        store: The store (path, alias, or None to discover it). Linked stores keep their own index.
        pythonpath: Directory to import the store's model modules from.
        wait: Wait for the store lock instead of failing when it is held.

    Returns:
        What was walked, written and reused.
    """
    location = open_store(store)
    with store_lock(location.store_path, wait=wait):
        rebuild_semantic_indexes(location.store_path, location.project_root, resolve_model_ref, pythonpath)
        rebuild_sections_indexes(location.store_path, location.project_root, resolve_model_ref, pythonpath)
        full = bool(compose_edge_index(location.store_path, include_linked=False, model_type_of=model_type_of).stale)
        return rebuild_edges_indexes(location.store_path, location.project_root, resolve_model_ref, pythonpath, full=full)


def _stale_target(model_name: str, doc_name: str | None) -> tuple[str, str]:
    """`(model, name)` from a model and a name, or from one `Model:name`.

    Raises:
        SLDBStoreError: neither form is given.
    """
    if doc_name is None:
        model_name, separator, doc_name = model_name.partition(":")
        if not separator:
            raise SLDBStoreError(f"mark_document_stale needs a model and a document name, or Model:name: {model_name!r}")
    elif not model_name:
        raise SLDBStoreError("mark_document_stale needs a model name")
    return model_name, doc_name
