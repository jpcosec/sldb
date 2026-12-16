"""Each store has its own index; a federated read walks the linked stores (as
`load_runtime_documents(include_linked=True)` does) and qualifies what is theirs with the
name they are linked under: `<store>:st/Model/name`."""

from __future__ import annotations

from pathlib import Path

from sldb.store.edge_index.node_ids import STORE_NODE_ID
from sldb.store.models import EdgeContribution, EdgeNodeRecord, EdgeRecord
from sldb.store.edge_index.node_id_reading import kind
from sldb.store.edge_index.node_id_legacy import as_node_id
from sldb.store.edge_index.node_id_parts import store_of



def federated_stores(store_path: Path, include_linked: bool) -> list[tuple[Path, str | None]]:
    """(store path, link name) of the store itself (name None) and, breadth first and once
    each, of every store reachable through links."""
    from sldb.store.federated_documents import linked_stores

    found: list[tuple[Path, str | None]] = [(store_path.resolve(), None)]
    for current, _ in found if include_linked else []:
        known = {path for path, _ in found}
        found += [(path, name) for path, name in linked_stores(current) if path not in known]
    return found


def qualify_id(node_id: str, store_name: str | None) -> str:
    """The id as read from a linked store's shard, made absolute: documents and sections get
    the store's name unless they already name a store; models, fields, tags, relation types
    and anchors are one vocabulary across stores and stay as they are."""
    if store_name is None:
        return node_id
    if node_id == STORE_NODE_ID:
        return f"{store_name}:{STORE_NODE_ID}"
    if kind(node_id) not in ("document", "section") or store_of(node_id) is not None:
        return node_id
    return f"{store_name}:{as_node_id(node_id)}"


def qualify(part: EdgeContribution, store_name: str | None) -> EdgeContribution:
    """A linked store's contribution with every id qualified and every edge marked `from_store`
    (so a check of this store tells its own edges from its links'); the local store's, untouched."""
    if store_name is None:
        return part
    nodes = [_qualified_node(n, store_name) for n in part.nodes]
    edges = [EdgeRecord(source=qualify_id(e.source, store_name), target=qualify_id(e.target, store_name), relation=e.relation, metadata={**e.metadata, "from_store": store_name}) for e in part.edges]
    return EdgeContribution(nodes=nodes, edges=edges)


def _qualified_node(node: EdgeNodeRecord, store_name: str) -> EdgeNodeRecord:
    new_id = qualify_id(node.id, store_name)
    if new_id == node.id:
        return node
    return node.model_copy(update={"id": new_id, "semantics": {**node.semantics, "store": store_name}, "facets": {}})
