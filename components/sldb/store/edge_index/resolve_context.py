"""What the rules that span documents read of the whole index besides its node ids, gathered
once per composition instead of once per rule: which document owns each project path, the
declared relation types, the export ids that name a `relation_type` node, and the registered
models with their bases. `layered_compose.finalize_edges` applies every rule to any slice of the edges
with it, so a composition that changed one document finalizes only the slices that read what
moved (`layered_compose`)."""

from __future__ import annotations

from dataclasses import dataclass
from posixpath import normpath
from typing import Any, Iterable

from sldb.store.edge_index.node_ids import RELATION_TYPE_MODEL, doc_node_id
from sldb.store.models import EdgeNodeRecord
from sldb.store.edge_index.node_id_reading import kind
from sldb.store.edge_index.node_id_parts import is_document, model_of



@dataclass(frozen=True)
class ResolveContext:
    """`nodes` and `owners` are read by key only (`in`, `get`), so a caller may hand a recording
    view of them (`layered_compose`); the other three are compared whole between compositions."""

    nodes: Any
    owners: Any
    relation_types: dict[str, dict[str, Any]]
    moved: dict[str, str]
    models: tuple[tuple[str, tuple[str, ...]], ...]

    @classmethod
    def of(cls, nodes: dict[str, EdgeNodeRecord]) -> "ResolveContext":
        """The context of a whole composed node map."""
        return cls.over(nodes, nodes.values())

    @classmethod
    def over(cls, nodes: Any, special: Iterable[EdgeNodeRecord]) -> "ResolveContext":
        """The context of `nodes`, built from `special`: in node order, at least every local
        document, relation type and model node of `nodes` (any other node adds nothing)."""
        special = list(special)
        return cls(nodes, owners_by_path(special), relation_types_of(special), moved_of(special), models_of(special))


def relation_types_of(nodes: dict[str, EdgeNodeRecord] | Iterable[EdgeNodeRecord]) -> dict[str, dict[str, Any]]:
    """Relation type name -> the payload of the RelationTypeDoc that declares it."""
    return {n.semantics.get("name", ""): n.semantics for n in _records(nodes) if n.node_type == "relation_type"}


def owners_by_path(nodes: dict[str, EdgeNodeRecord] | Iterable[EdgeNodeRecord]) -> dict[str, str]:
    """Project-relative path -> node id of the document tracked at it.

    A linked store's documents are left out: its paths are relative to its own root, so the
    same path can name a document in each store and a ref means the composing store's one.
    """
    owners: dict[str, str] = {}
    for node in _records(nodes):
        # A section's semantics carry a `path` too (its heading path): only documents own files.
        path = node.semantics.get("path") if is_document(node.id) else None
        if path and not node.semantics.get("store"):
            owners.setdefault(normalized_ref(str(path)), node.id)
    return owners


def normalized_ref(path: str) -> str:
    """A ref and a tracked path compared the way the renderer resolves them, under the root."""
    return normpath(path.strip().strip("`").replace("\\", "/")).lstrip("/")


def moved_of(nodes: Iterable[EdgeNodeRecord]) -> dict[str, str]:
    """A RelationTypeDoc's document node id -> its `relation_type` node id."""
    return {doc_node_id(f"{RELATION_TYPE_MODEL}:{n.semantics['doc']}"): n.id for n in nodes if n.node_type == "relation_type" and n.semantics.get("doc")}


def models_of(nodes: Iterable[EdgeNodeRecord]) -> tuple[tuple[str, tuple[str, ...]], ...]:
    """(name, base models) of every model node, in node order."""
    return tuple((model_of(n.id), tuple(n.semantics.get("base_models") or [])) for n in nodes if kind(n.id) == "model")


def is_special(node: EdgeNodeRecord) -> bool:
    """Whether the node adds to a context: a local document with a path, a relation type, a model."""
    if is_document(node.id):
        return bool(node.semantics.get("path")) and not node.semantics.get("store")
    return node.node_type == "relation_type" or kind(node.id) == "model"


def _records(nodes: dict[str, EdgeNodeRecord] | Iterable[EdgeNodeRecord]) -> Iterable[EdgeNodeRecord]:
    return nodes.values() if isinstance(nodes, dict) else nodes
