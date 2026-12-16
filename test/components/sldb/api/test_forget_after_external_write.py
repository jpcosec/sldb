"""Tras escribir un shard por fuera de la API, `sldb.api.forget_process_caches(store)`
deja el proceso como si nunca hubiera leído ese store: incluye las invalidaciones de
`documents_hash.new_operation`, del índice, de los shards y del runtime, sin reabrir
nada a mano. Y `SLDBDocumentTargetError` sale de la raíz de `sldb.api`."""
from __future__ import annotations

import sldb.api as api
from sldb.core.exceptions import SLDBDocumentTargetError
from sldb.store import documents_hash
from sldb.store.documents_hash_state import GEN
from sldb.store.io import index_db
from sldb.store.io.shard_cache import _ON_INVALIDATE
from sldb.store.io.shards import load_document_shard
from sldb.store.query import load_runtime_documents
from sldb.store.runtime_cache_signature import _FORCE_SWEEP
from sldb.store.shard_paths import documents_shard_path


def test_api_exports_document_target_error():
    assert api.SLDBDocumentTargetError is SLDBDocumentTargetError
    assert issubclass(api.SLDBDocumentTargetError, api.SLDBError)


def _doc(api_store):
    docs = load_runtime_documents(api_store.store, api.resolve_model_ref, api_store.pythonpath)
    return next(d for d in docs if d.name == "login")


def test_external_shard_write_is_read_after_forget_process_caches(api_store):
    assert _doc(api_store).semantic_tags != ["external"]
    probes: list[int] = []

    def probe() -> None:
        probes.append(1)

    _ON_INVALIDATE.append(probe)
    try:
        path = documents_shard_path(api_store.store, "TicketDoc", "login")
        changed = load_document_shard(path).model_copy(update={"semantic_tags": ["external"]})
        index_db.write(index_db.key_of(path), changed.model_dump())  # por fuera: fila directa, sin pasar por la API
        assert _doc(api_store).semantic_tags != ["external"], "sin invalidar, la lectura sigue sirviendo lo cacheado"
        api.forget_process_caches(api_store.store)
    finally:
        _ON_INVALIDATE.remove(probe)
    assert probes == [1], "forget_process_caches(store) corre invalidate_shard_cache (y sus callbacks)"
    assert GEN.get(str(api_store.store), 0) >= 1, "forget_process_caches(store) corre documents_hash.new_operation(store)"
    assert str(api_store.store) in _FORCE_SWEEP, "forget_process_caches(store) corre invalidate_runtime_cache(store)"
    assert _doc(api_store).semantic_tags == ["external"]
    assert documents_hash.entries_of(api_store.store, "TicketDoc")[0].semantic_tags == ["external"]
