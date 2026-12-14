"""A composed edge index kept in memory and brought current by what moved (`compose_edge_index`
in a long-lived process, and in any process from its second composition on).

Each step is redone only where its inputs moved: a store is read again only when its index
generation moved (`store_layer`); the merge is redone whole and compared with the previous
one by node identity (the delta); the rules are applied per contribution
(`finalize_edges`), each result kept with what it read; an anchoring node's states are
kept likewise (`layered_anchors`). The result equals composing everything from scratch
(tests/store/test_layered_compose.py). What comes from outer axes is handed in by
`compose` (`outer_rules`); the layers are shared (`shared_layers`).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from itertools import chain
from typing import Any

from sldb.store.edge_index.edge_index import EdgeIndex
from sldb.store.edge_index.edge_maps import EdgeMaps
from sldb.store.edge_index.finalize_edges import delta_of, finalize_edges, finalize_parts  # noqa: F401 - finalize_edges re-exported
from sldb.store.edge_index.finalized_contribution import Finalized
from sldb.store.edge_index.inherited_fields import inheriting, with_inherited
from sldb.store.edge_index.layered_anchors import LayeredAnchors
from sldb.store.edge_index.live_stale import ModelTypeOf
from sldb.store.edge_index.merged_nodes import Merged, merge_parts
from sldb.store.edge_index.outer_rules import OuterRules  # noqa: F401 - re-exported
from sldb.store.edge_index.resolve_context import ResolveContext
from sldb.store.edge_index.shared_layers import _LAYERS, forget_layers, shared_layer  # noqa: F401 - _LAYERS, forget_layers re-exported
from sldb.store.edge_index.store_layer import StoreLayer
from sldb.store.models import EdgeNodeRecord


@dataclass
class LayeredComposition:
    stores: list[tuple]
    exclude_tags: frozenset[str]
    model_type_of: ModelTypeOf | None
    rules: OuterRules
    layers: list[StoreLayer] = field(default_factory=list)
    index: EdgeIndex | None = None
    merged: Merged | None = None
    context: tuple | None = None
    owners: dict[str, str] = field(default_factory=dict)
    finals: dict[tuple, Finalized] = field(default_factory=dict)
    versions: list[int] = field(default_factory=list)
    maps: EdgeMaps = field(default_factory=EdgeMaps)

    def __post_init__(self) -> None:
        self.layers = [shared_layer(path, name, self.exclude_tags, self.rules.qualify) for path, name in self.stores]
        self.anchorer = LayeredAnchors(self.rules, self.layers, self.model_type_of)

    def compose(self, signatures: tuple) -> EdgeIndex:
        """The index at `signatures` (one `shards_signature` per store, in order)."""
        versions = [layer.refresh(sig) for layer, sig in zip(self.layers, signatures)]
        if self.index is not None and versions == self.versions:
            return self.index
        self.versions = versions
        merged = merge_parts(self._parts())
        delta = delta_of(self.merged.raw if self.merged else {}, merged.raw)
        self._finalize_all(ResolveContext.over(merged.stamped, merged.special), merged, delta)
        nodes, fields = self._anchored_and_inherited(merged, delta)
        return self._build_index(nodes, fields)

    def _finalize_all(self, ctx: ResolveContext, merged: Merged, delta: set[str]) -> None:
        """The context, and the contributions finalized again: every one when the relation
        types, moved ids or models moved (`whole`), else those that read a delta id or a moved owner."""
        whole = self.context != (ctx.relation_types, ctx.moved, ctx.models)
        paths = {p for p in self.owners.keys() | ctx.owners.keys() if self.owners.get(p) != ctx.owners.get(p)}
        self.merged, self.context, self.owners = merged, (ctx.relation_types, ctx.moved, ctx.models), ctx.owners
        self.finals = finalize_parts(list(self._parts()), self.finals, ctx, delta, paths, whole, self.rules.composes)

    def _anchored_and_inherited(self, merged: Merged, delta: set[str]) -> tuple[dict[str, EdgeNodeRecord], dict[str, list[str]]]:
        """The merged nodes anchored (`layered_anchors`), then with their inherited fields."""
        nodes, fields = self.anchorer.anchored(merged, delta, list(self._parts()))
        if self.model_type_of is not None:
            nodes = with_inherited(nodes, inheriting(nodes, self.anchorer.classes_map()[0], self.rules.class_key), fields)
        return nodes, fields

    def _build_index(self, nodes: dict[str, EdgeNodeRecord], fields: dict[str, list[str]]) -> EdgeIndex:
        """The `EdgeIndex` of the finals, with its adjacency maps brought current."""
        finals = list(self.finals.values())
        self.index = EdgeIndex(nodes=nodes, edges=list(chain.from_iterable(f.kept for f in finals)), problems=list(chain.from_iterable(f.problems for f in finals)),
                               stale=list(chain.from_iterable(layer.stale for layer in self.layers)), unresolved_references=list(chain.from_iterable(f.unresolved for f in finals)),
                               payload_fields=fields)
        self.index.use_maps(*self.maps.update(self.finals))
        return self.index

    def facts(self) -> list[list[dict[str, Any]]]:
        """Each store's `live_stale` facts, in store order."""
        return [layer.facts for layer in self.layers]

    def _parts(self):
        return ((i, part) for i, layer in enumerate(self.layers) for part in layer.parts)
