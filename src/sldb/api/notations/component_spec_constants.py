"""Constants of the component spec built from a graph (migrated from `spec2viz.graph_import`)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable, NamedTuple

# Nodos del grafo: id -> tipo de nodo tal como lo entrega la fuente.
GraphNodes = dict[str, str]
# Aristas del grafo: (source, target, relation).
GraphEdges = list[tuple[str, str, str]]
# Atributos por nodo que la fuente declara (grafo de fuente Python de sldb): label, kind, module.
GraphAttrs = dict[str, dict[str, str]]

# `ast.node_kind` de un simbolo Python -> kind del nodo cuando no hay `semantics.kind`.
_AST_KINDS = {
    "ClassDef": "class",
    "FunctionDef": "function",
    "AsyncFunctionDef": "function",
    "Assign": "variable",
    "AnnAssign": "variable",
}

SLDB_SCHEME = "sldb://"

# Tipos de nodo que se conservan si el usuario no indica `--node-type`.
DEFAULT_NODE_TYPES: tuple[str, ...] = ("document", "model")

# Relaciones estructurales que solo agregan ruido en un diagrama de componentes.
DEFAULT_EXCLUDED_RELATIONS: tuple[str, ...] = (
    "has_section",
    "tagged_as",
    "has_document",
    "has_field",
    "has_model",
    "names",
    "semantic_parent",
    "semantic_equivalent",
    "applies_to_source",
    "applies_to_target",
)

# Relacion que se vuelve anidamiento (`contains`) en vez de arista.
CONTAINS_RELATION = "contains"

# Palabras que mermaid interpreta como sintaxis si aparecen como id de nodo.
_RESERVED_IDS = frozenset({"end", "graph", "subgraph", "style", "class", "click", "classDef", "linkStyle", "direction"})


@dataclass(frozen=True)
class GraphFilter:
    """What of the graph enters the spec.

    `node_types`: canonical types to keep (`document`, `model`, ...; the `sldb_` prefix is
    accepted); empty is `DEFAULT_NODE_TYPES`. `models`: only documents of these models (other
    nodes are untouched). `relations`: a whitelist that overrides `exclude_relations`, whose
    None is `DEFAULT_EXCLUDED_RELATIONS`. `drop_isolated`: drop nodes left with no edge and no
    nesting. `module_prefixes`: Python module scope (`sldb.selfdoc`); an edge or `contains`
    with an end outside it is dropped, nothing is left hanging.
    """

    node_types: Iterable[str] = ()
    models: Iterable[str] = ()
    relations: Iterable[str] = ()
    exclude_relations: Iterable[str] | None = None
    drop_isolated: bool = False
    module_prefixes: Iterable[str] = field(default_factory=tuple)


@dataclass(frozen=True)
class SpecHeader:
    """The spec's id and title, and the source named in its description."""

    spec_id: str = "sldb-graph"
    title: str = "sldb graph"
    source: str = "graph"


class NodeFields(NamedTuple):
    """Payload fields that name a node: with `payloads` (node id -> document payload), the label
    and kind come from `label` and `kind`, and documents sharing a `group` value (a field or
    `tag:<namespace>`) nest in one container node. What is missing falls back to id and model."""

    payloads: dict = {}
    label: str | None = None
    kind: str | None = None
    group: str | None = None
