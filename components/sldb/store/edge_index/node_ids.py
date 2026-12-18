"""Node ids and vocabulary of the edge index: a node id is the thing's canonical address
(docs/addressability_model.md): `st/Model/name`, `st/Model/name#section`, `st/Model`,
`st/Model/@field`, `se/tag`, `st`; a linked store's things carry its `store:` prefix. Two kinds
the grammar does not name keep a reference spelling: `file:<path>` and `anchor:<symbol>`. The
old `sldb://<kind>/...` ids are still read (`kind`, `bare`, `as_node_id`), never written."""

from __future__ import annotations

from sldb.store.doc_export_id import export_id_of

# 2: a model's declared reference fields (`__references__`, `__containment__`) contribute
# `references` / `contains` edges, so shards built under version 1 are missing them.
# 3: a model's `__compositions__` contribute `composes` edges, so shards built under 2 are
# missing them; their target is resolved from a path when the index is composed.
# 5: a document node carries its projected payload, field_hashes, source_hash and the model's
# contract_signature (GO04), so shards built under 4 lack them and read as stale.
# 6: a RelationDoc end written `file:<path>` is a `file` node (then `sldb://file/<path>`) contributed
# by the relation's own shard, so shards built under 5 made such an end a document node that
# names nothing and dropped the edge.
# 7: a document's text links (`[[destino]]`, `[predicado:: [[destino]]]`, `![[doc]]`) contribute
# `references`/`composes` edges with `origin: "text"`, so shards built under 6 lack them.
# 8: the payload projection keeps dicts and lists of objects too, so shards built
# under 7 lack those fields and read as stale.
# 9: node ids are canonical addresses (AD04), so shards built under 8 hold `sldb://` ids.
EDGE_INDEX_VERSION = "9"
STORE_NODE_ID = "st"
RELATION_TYPE_MODEL = "RelationTypeDoc"
RELATION_MODEL = "RelationDoc"
ANCHOR_TAG = "type.knowledge.anchor"


FILE_PREFIX = "file:"
FILE_NODE_PREFIX = "file:"
ANCHOR_NODE_PREFIX = "anchor:"
FILE_NODE_TYPE = "file"


def doc_node_id(export_id: str) -> str:
    """Node id of a document, from its export id `Model:name` (`store:Model:name` if linked) or
    its canonical address, which comes back as it is. A name with no model names no document: it
    gets an id no node has (`unresolved:doc/<name>`), so a lookup misses instead of failing."""
    export_id = export_id_of(export_id)
    if ":" not in export_id:
        return f"unresolved:doc/{export_id}"
    store, model, name = export_parts(export_id)
    return f"{store + ':' if store else ''}st/{model}/{name}"


def file_node_id(path: str) -> str:
    """Node id of a versioned file, from the path a `file:<path>` end names."""
    return f"{FILE_NODE_PREFIX}{path}"


def file_path(ref: str) -> str | None:
    """The path a `file:<path>` reference names, or None when `ref` is not one (an empty path is not a file reference)."""
    return ref[len(FILE_PREFIX):].strip() if ref.startswith(FILE_PREFIX) and ref[len(FILE_PREFIX):].strip() else None


def endpoint_node_id(ref: str) -> str:
    """Node id a RelationDoc end names: a `file:<path>` its file node, anything else its document's."""
    return file_node_id(path) if (path := file_path(ref)) is not None else doc_node_id(ref)


def is_file_node_id(node_id: str) -> bool:
    """Whether `node_id` is a versioned file's node."""
    return node_id.startswith(FILE_NODE_PREFIX)


def section_node_id(export_id: str, section_path: str) -> str:
    """Node id of one section of the document `export_id`."""
    return f"{doc_node_id(export_id)}#{section_path}"


def model_node_id(name: str) -> str:
    """Node id of a registered model."""
    return f"st/{name}"


def field_node_id(model: str, field: str) -> str:
    """Node id of one field of a model."""
    return f"st/{model}/@{field}"


def tag_node_id(tag: str) -> str:
    """Node id of a semantic tag."""
    return f"se/{tag}"


def relation_type_node_id(name: str) -> str:
    """Node id of a relation type: the address of its RelationTypeDoc, by the type's `name`."""
    return f"st/{RELATION_TYPE_MODEL}/{name}"


def anchor_node_id(symbol: str) -> str:
    """Node id of an anchor (an alias word)."""
    return f"{ANCHOR_NODE_PREFIX}{symbol}"


def export_parts(export_id: str) -> tuple[str | None, str, str]:
    """`(store, model, name)` of an export id `Model:name` or `store:Model:name`."""
    parts = export_id.split(":", 2)
    if len(parts) < 2:
        raise ValueError(f"not an export id (Model:name): {export_id!r}")
    return (None, *parts) if len(parts) == 2 else (parts[0] or None, parts[1], parts[2])  # type: ignore[return-value]




from sldb.store.edge_index.node_id_reading import bare, kind  # noqa: E402, F401  (re-exported: they read the ids above)




from sldb.store.edge_index.node_id_legacy import as_node_id  # noqa: E402, F401  (re-exported)
