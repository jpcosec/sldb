"""A composed edge index kept in memory and brought current by what moved (`compose_edge_index`
in a long-lived process, and in any process from its second composition on).

Composing is: every store's contributions merged in order (the first contributor of a node
id wins), the anchor states derived on the anchoring documents' nodes, and the rules that
span documents applied to the merged edges (`resolve.finalize_edges`). Each step is redone
only where its inputs moved:

- a store is read again only when its index generation moved, and then only the records
  whose rev moved (`store_layer`);
- the merge is redone whole (dict building, no copies) and compared with the previous one by
  the identity of each winning node as read: the ids whose node is new, gone or another
  object are the delta;
- the rules are applied per contribution, each one's result kept with the node ids and owner
  paths it read (`RecordingMap`); a contribution is finalized again when its edges are new or
  it read an id of the delta or an owner path that moved. A moved relation type or model
  node (what every contribution may read) finalizes every one;
- an anchoring node's states are kept with the ids they read, and derived again likewise.

The result equals composing everything from scratch (tests/store/test_layered_compose.py).
What it applies from outer axes (the `composes` targets of `relaciones`, the anchor states of
`anclaje`, the qualification of `varios_stores`) is handed in by `compose` (`OuterRules`)."""

from __future__ import annotations

from dataclasses import dataclass, field
from itertools import chain
from pathlib import Path
from typing import Any, Callable

from sldb.store.edge_index.inherited_fields import inheriting, with_inherited
from sldb.store.edge_index.edge_index import EdgeIndex
from sldb.store.edge_index.edge_maps import EdgeMaps, adjacency
from sldb.store.edge_index.live_stale import ModelTypeOf
from sldb.store.edge_index.resolve import resolved_with
from sldb.store.edge_index.resolve_context import ResolveContext
from sldb.store.edge_index.store_layer import StoreLayer
from sldb.store.models import EdgeNodeRecord, EdgeRecord


@dataclass(frozen=True)
class OuterRules:
    """What composing applies from outer axes, as `compose` hands it in: `qualify`
    (`federation.qualify`), `composes` (`composition_targets.composition_resolved`), and of
    `doc_anchor_states` its `SUFFIX`, `field_states`, `nodes_current`, `store_classes`,
    `class_key` and `anchor_fields`."""

    qualify: Callable
    composes: Callable
    suffix: str
    field_states: Callable
    nodes_current: Callable
    store_classes: Callable
    class_key: Callable
    anchor_fields: Callable


class RecordingMap:
    """A read-only view of a dict that remembers every key asked for."""

    __slots__ = ("data", "seen")

    def __init__(self, data: dict) -> None:
        self.data, self.seen = data, set()

    def __contains__(self, key: Any) -> bool:
        self.seen.add(key)
        return key in self.data

    def get(self, key: Any, default: Any = None) -> Any:
        self.seen.add(key)
        return self.data.get(key, default)


@dataclass(frozen=True)
class Finalized:
    """One contribution's edges after the rules, with what the rules read to get them."""

    edges: list[EdgeRecord]
    kept: list[EdgeRecord]
    problems: list[str]
    unresolved: list[Any]
    ids: frozenset[str]
    paths: frozenset[str]
    out: dict[str, list[EdgeRecord]]
    into: dict[str, list[EdgeRecord]]


@dataclass
class Merged:
    """The winning node of every id, as read and as stamped, and the context nodes in order."""

    raw: dict[str, EdgeNodeRecord]
    stamped: dict[str, EdgeNodeRecord]
    special: list[EdgeNodeRecord]


@dataclass
class LayeredComposition:
    stores: list[tuple[Path, str | None]]
    exclude_tags: frozenset[str]
    model_type_of: ModelTypeOf | None
    rules: OuterRules
    layers: list[StoreLayer] = field(default_factory=list)
    index: EdgeIndex | None = None
    merged: Merged | None = None
    context: tuple | None = None
    owners: dict[str, str] = field(default_factory=dict)
    finals: dict[tuple, Finalized] = field(default_factory=dict)
    anchors: dict[str, tuple] = field(default_factory=dict)
    classes: tuple[tuple, dict] = ((), {})
    versions: list[int] = field(default_factory=list)
    maps: EdgeMaps = field(default_factory=EdgeMaps)

    def __post_init__(self) -> None:
        self.layers = [shared_layer(path, name, self.exclude_tags, self.rules.qualify) for path, name in self.stores]

    def compose(self, signatures: tuple) -> EdgeIndex:
        """The index at `signatures` (one `shards_signature` per store, in order)."""
        versions = [layer.refresh(sig) for layer, sig in zip(self.layers, signatures)]
        if self.index is not None and versions == self.versions:
            return self.index
        self.versions = versions
        merged = self._merge()
        delta = _delta(self.merged.raw if self.merged else {}, merged.raw)
        ctx = ResolveContext.over(merged.stamped, merged.special)
        whole = self.context != (ctx.relation_types, ctx.moved, ctx.models)
        paths = {p for p in self.owners.keys() | ctx.owners.keys() if self.owners.get(p) != ctx.owners.get(p)}
        self.merged, self.context, self.owners = merged, (ctx.relation_types, ctx.moved, ctx.models), ctx.owners
        self._finalize(ctx, delta, paths, whole)
        nodes, fields = self._anchored(merged, delta)
        if self.model_type_of is not None:
            nodes = with_inherited(nodes, inheriting(nodes, self._classes()[0], self.rules.class_key), fields)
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

    def _merge(self) -> Merged:
        raw: dict[str, EdgeNodeRecord] = {}
        stamped: dict[str, EdgeNodeRecord] = {}
        for _, part in self._parts():
            for read, node in zip(part.raw, part.nodes):
                if read.id not in raw:
                    raw[read.id], stamped[read.id] = read, node
        special = [n for _, part in self._parts() for n in part.special if stamped.get(n.id) is n]
        return Merged(raw, stamped, special)

    def _finalize(self, ctx: ResolveContext, delta: set[str], paths: set[str], whole: bool) -> None:
        finals: dict[tuple, Finalized] = {}
        for i, part in self._parts():
            known = self.finals.get((i, part.key))
            if whole or known is None or known.edges is not part.edges or not known.ids.isdisjoint(delta) or not known.paths.isdisjoint(paths):
                known = _finalized(ctx, part.edges, self.rules.composes)
            finals[(i, part.key)] = known
        self.finals = finals

    def _anchored(self, merged: Merged, delta: set[str]) -> tuple[dict[str, EdgeNodeRecord], dict[str, list[str]]]:
        """The nodes with the anchoring ones derived (`doc_anchor_states.with_anchor_states`),
        and the payload fields per model with their `__anchor_state` entries."""
        fields: dict[str, list[str]] = {}
        for model, projected in chain.from_iterable(layer.fields for layer in self.layers):
            fields.setdefault(model, projected)
        if self.model_type_of is None:
            return merged.stamped, fields
        classes, same_classes = self._classes()
        nodes, added, anchors = dict(merged.stamped), {}, {}
        for _, part in self._parts():
            for node in part.documents:
                if merged.stamped.get(node.id) is node and (names := self._anchor_names(node, classes)):
                    anchors[node.id] = entry = self._anchor(node, names, merged, classes, delta if same_classes else None)
                    nodes[node.id] = entry[3]
                    added.setdefault(node.node_type, set()).update(f + self.rules.suffix for f in names)
        self.anchors = anchors
        for model, suffixes in added.items():
            fields[model] = sorted(set(fields.get(model) or []) | suffixes)
        return nodes, fields

    def _anchor(self, node: EdgeNodeRecord, names: list[str], merged: Merged, classes: dict, delta: set[str] | None) -> tuple:
        """(node as read, ids read, states, derived node, node as stamped): the known one while
        nothing it read moved, derived again from the known states when only its stamp moved."""
        read = merged.raw[node.id]
        known = self.anchors.get(node.id)
        if known is not None and delta is not None and known[0] is read and known[1].isdisjoint(delta):
            return known if known[4] is node else (read, known[1], known[2], _derived(node, known[2]), node)
        recording = RecordingMap(merged.stamped)
        store = node.semantics.get("store")
        current = self.rules.nodes_current(recording, classes, f"{store}:" if store else "")
        states = {f + self.rules.suffix: self.rules.field_states(node.payload[f], current) for f in names}
        return read, frozenset(recording.seen), states, _derived(node, states), node

    def _classes(self) -> tuple[dict, bool]:
        """(store path, model) -> class, loaded again only when a store's models moved; and
        whether it is the same as last time."""
        models = tuple(layer.models for layer in self.layers)
        if self.classes[0] == models:
            return self.classes[1], True
        self.classes = (models, self.rules.store_classes([layer.path for layer in self.layers], self.model_type_of))
        return self.classes[1], False

    def _anchor_names(self, node: EdgeNodeRecord, classes: dict) -> list[str]:
        """The node's `__doc_anchors__` fields its payload holds (`doc_anchor_states._derived`)."""
        cls = classes.get(self.rules.class_key(node))
        if cls not in _FIELDS:
            _FIELDS[cls] = self.rules.anchor_fields(cls)
        return [f for f in _FIELDS[cls] if f in node.payload]


_LAYERS: dict[tuple, StoreLayer] = {}


def shared_layer(path: Path, name: str | None, exclude_tags: frozenset[str], qualify: Callable) -> StoreLayer:
    """One layer per (store, link name, excluded tags), shared by every composition reading it:
    the calling store read alone and read with its links is read once per write."""
    key = (str(path), name, exclude_tags)
    if key not in _LAYERS:
        _LAYERS[key] = StoreLayer(path, name, exclude_tags, qualify)
    return _LAYERS[key]


def forget_layers() -> None:
    _LAYERS.clear()


def finalize_edges(ctx: ResolveContext, edges: list[EdgeRecord], composes: Callable) -> tuple[list[EdgeRecord], list[str], list[Any]]:
    """What composing does to merged edges, every rule in order: `composes` targets
    (`composition_targets.composition_resolved`), then `resolve.resolved_with`; edge by edge,
    so a slice at a time."""
    return resolved_with(ctx, [composes(e, ctx.owners) for e in edges])


def _finalized(ctx: ResolveContext, edges: list[EdgeRecord], composes: Callable) -> Finalized:
    nodes, owners = RecordingMap(ctx.nodes), RecordingMap(ctx.owners)
    kept, problems, unresolved = finalize_edges(ResolveContext(nodes, owners, ctx.relation_types, ctx.moved, ctx.models), edges, composes)
    return Finalized(edges, kept, problems, unresolved, frozenset(nodes.seen), frozenset(owners.seen), *adjacency(kept))


def _delta(before: dict[str, EdgeNodeRecord], after: dict[str, EdgeNodeRecord]) -> set[str]:
    """Ids whose winning node is new, gone, or another object than before."""
    delta = {key for key, node in after.items() if before.get(key) is not node}
    delta.update(key for key in before if key not in after)
    return delta


_FIELDS: dict[Any, list[str]] = {}


def _derived(node: EdgeNodeRecord, states: dict[str, Any]) -> EdgeNodeRecord:
    return node.model_copy(update={"payload": {**node.payload, **states}})
