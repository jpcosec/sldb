"""Node ids and vocabulary of the edge index: `sldb://<kind>/...`, stable across releases."""

from __future__ import annotations

# 2: a model's declared reference fields (`__references__`, `__containment__`) contribute
# `references` / `contains` edges, so shards built under version 1 are missing them.
# 3: a model's `__compositions__` contribute `composes` edges, so shards built under 2 are
# missing them; their target is resolved from a path when the index is composed.
# 5: a document node carries its projected payload, field_hashes, source_hash and the model's
# contract_signature (GO04), so shards built under 4 lack them and read as stale.
# 6: a RelationDoc end written `file:<path>` is a `file` node (`sldb://file/<path>`) contributed
# by the relation's own shard, so shards built under 5 made such an end a document node that
# names nothing and dropped the edge.
# 7: a document's text links (`[[destino]]`, `[predicado:: [[destino]]]`, `![[doc]]`) contribute
# `references`/`composes` edges with `origin: "text"`, so shards built under 6 lack them.
# 8: the payload projection keeps dicts and lists of objects too, so shards built
# under 7 lack those fields and read as stale.
EDGE_INDEX_VERSION = "8"
STORE_NODE_ID = "sldb://store"
RELATION_TYPE_MODEL = "RelationTypeDoc"
RELATION_MODEL = "RelationDoc"
ANCHOR_TAG = "type.knowledge.anchor"


FILE_PREFIX = "file:"
FILE_NODE_PREFIX = "sldb://file/"
FILE_NODE_TYPE = "file"


def doc_node_id(export_id: str) -> str:
    """Node id of a document, from its export id `Model:name` (`store:Model:name` if linked)."""
    return f"sldb://document/{export_id}"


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
    return f"sldb://section/{export_id}#{section_path}"


def model_node_id(name: str) -> str:
    """Node id of a registered model."""
    return f"sldb://model/{name}"


def field_node_id(model: str, field: str) -> str:
    """Node id of one field of a model."""
    return f"sldb://field/{model}.{field}"


def tag_node_id(tag: str) -> str:
    """Node id of a semantic tag."""
    return f"sldb://semantic_tag/{tag}"


def relation_type_node_id(name: str) -> str:
    """Node id of a relation type (the `name` of a tracked RelationTypeDoc)."""
    return f"sldb://relation_type/{name}"


def anchor_node_id(symbol: str) -> str:
    """Node id of an anchor (an alias word)."""
    return f"sldb://anchor/{symbol}"


def as_node_id(node_or_export_id: str) -> str:
    """A node id as given; a bare export id (`Model:name`) read as its document's node id,
    a `file:<path>` reference as its file node's."""
    if node_or_export_id.startswith("sldb://"):
        return node_or_export_id
    return endpoint_node_id(node_or_export_id)


def kind(node_id: str) -> str | None:
    """The `<kind>` of an `sldb://<kind>/...` id (document, model, semantic_tag, ...)."""
    if node_id.startswith("sldb://"):
        rest = node_id[len("sldb://") :]
        return rest.split("/", 1)[0] if "/" in rest else None
    return None


def bare(node_id: str) -> str:
    """The id without its `sldb://<kind>/` prefix; a file node's is its `file:<path>` reference,
    one without a prefix passes through."""
    if is_file_node_id(node_id):
        return f"file:{node_id[len(FILE_NODE_PREFIX):]}"
    if node_id.startswith("sldb://"):
        rest = node_id[len("sldb://") :]
        return rest.split("/", 1)[1] if "/" in rest else rest
    return node_id
