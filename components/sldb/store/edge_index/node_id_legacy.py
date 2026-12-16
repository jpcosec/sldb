"""Old `sldb://<kind>/...` node ids, still accepted as input: each is rewritten to its
canonical address (AD04); none is written."""

from __future__ import annotations

from sldb.store.edge_index.node_id_reading import _OLD, _old_bare, kind


def as_node_id(node_or_export_id: str) -> str:
    """A node id as given, in its canonical form (an old `sldb://` id rewritten); a bare
    export id (`Model:name`) read as its document's node id, `file:<path>` as its file's."""
    from sldb.store.edge_index.node_ids import endpoint_node_id

    if node_or_export_id.startswith(_OLD):
        return canonical_node_id(node_or_export_id)
    if kind(node_or_export_id) is not None:
        return node_or_export_id
    return endpoint_node_id(node_or_export_id)


def canonical_node_id(node_id: str) -> str:
    """The canonical id of an old `sldb://<kind>/...` id; any other id passes through."""
    from sldb.store.edge_index import node_ids as ids

    if not node_id.startswith(_OLD):
        return node_id
    found, rest = kind(node_id), _old_bare(node_id)
    builders = {"document": ids.doc_node_id, "model": ids.model_node_id, "semantic_tag": ids.tag_node_id,
                "relation_type": ids.relation_type_node_id, "anchor": ids.anchor_node_id}
    if found in builders:
        return builders[found](rest)
    return _canonical_other(found, rest, node_id)


def _canonical_other(found: str | None, rest: str, node_id: str) -> str:
    from sldb.store.edge_index import node_ids as ids

    if found == "section":
        return ids.section_node_id(*_split(rest, "#"))
    if found == "field":
        return ids.field_node_id(*_split(rest, "."))
    if found == "file":
        return rest  # `bare` of an old file id is already `file:<path>`
    return _store_id(node_id)


def _split(text: str, mark: str) -> tuple[str, str]:
    head, _, tail = text.partition(mark)
    return head, tail


def _store_id(node_id: str) -> str:
    """`sldb://store` is the local store's node, `sldb://store/<name>` a linked one's."""
    from sldb.store.edge_index.node_ids import STORE_NODE_ID

    name = node_id[len("sldb://store/"):] if node_id.startswith("sldb://store/") else ""
    return f"{name}:{STORE_NODE_ID}" if name else (STORE_NODE_ID if node_id == "sldb://store" else node_id)
