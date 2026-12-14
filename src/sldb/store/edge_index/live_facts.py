"""What `live_stale` needs of the shards, per model, as plain data.

`{model, model_ref, docs: [[name, path, source_stat, source_hash, has_node,
contract_signature]]}`: the composed index keeps it beside itself, so a later process
never re-reads the shards (`live_stale.stale_of_facts`).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.store import documents_hash
from sldb.store.edge_index.node_ids import doc_node_id
from sldb.store.io import load_store_index
from sldb.store.io.shard_compose import compose_edges_documents
from sldb.store.models import DocEdges


def live_facts(store_path: Path) -> list[dict[str, Any]]:
    """What `stale_of_facts` needs of the shards, per model (see the module docstring)."""
    states = _states_with_cached(store_path)
    return [_fact_of_model(store_path, m, states) for m in load_store_index(store_path).models]


def _states_with_cached(store_path: Path) -> dict[tuple[str, str], tuple[str, int, int]]:
    """`(model, name) -> (source_hash, mtime_ns, size)` of the index rows, with the stat a
    read verified unchanged (kept in `.sldb_cache/`, `stale_scan`) preferred when it was
    verified against the indexed hash, so this read does not open the file either."""
    from sldb.store.io import index_documents

    states = {(m, n): (h, t, z) for m, n, _, h, t, z in index_documents.document_states(store_path)}
    for (m, n), (t, z, h) in index_documents.cached_file_states(store_path).items():
        if (m, n) in states and states[(m, n)][0] == h:
            states[(m, n)] = (h, t, z)
    return states


def _fact_of_model(store_path: Path, m: Any, states: dict) -> dict[str, Any]:
    """One model's fact: its documents' shards against their tracked paths and index states."""
    paths = {e.name: e.path for e in documents_hash.entries_of(store_path, m.name)}
    shards = [s for s in compose_edges_documents(store_path, m.name, copy=False) if s.doc_name in paths]
    docs = [doc_fact(m.name, s, paths[s.doc_name], states.get((m.name, s.doc_name))) for s in shards]
    return {"model": m.name, "model_ref": m.model_ref, "docs": docs}


def doc_fact(model: str, shard: DocEdges, path: str, indexed: tuple[str, int, int] | None = None) -> list[Any]:
    """`indexed`: (source_hash, mtime_ns, size) the document's index row holds; when it signs the
    same text as the shard, its stat (kept current by the stale sweep) is the one compared."""
    node = next((n for n in shard.nodes if n.id == doc_node_id(f"{model}:{shard.doc_name}")), None)
    stat = None if shard.source_stat is None else list(shard.source_stat)
    if indexed is not None and indexed[0] == shard.source_hash and indexed[2] >= 0:
        stat = [indexed[1], indexed[2]]
    return [shard.doc_name, path, stat, shard.source_hash, node is not None, node.contract_signature if node else None]
