"""Shards -> one EdgeIndex: every store's contributions merged (the same node id is one node,
the first contributor's), the cross-document rules applied. Composed once per state of the
shards: the result is kept while no store's index generation has moved, and brought current
by what moved (`layered_compose`) when one has. A one-shot process first looks for the index an
earlier process kept on disk (`composed_disk`) and keeps what it composes there; a long-lived
one (a command scope is open: `sldb.resident`) keeps it in memory only."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

from sldb.ports.command_scope import current
from sldb.store.edge_index.compose_lock import compose_lock
from sldb.store.edge_index.composed_reading import read_from_disk, save_to_disk, with_live_stale
from sldb.store.edge_index import doc_anchor_states as anchors
from sldb.store.edge_index.composition_targets import composition_resolved, resolve_composition_edges
from sldb.store.edge_index.doc_anchor_states import with_anchor_states
from sldb.store.edge_index.edge_index import EdgeIndex
from sldb.store.edge_index.federation import federated_stores, qualify
from sldb.store.edge_index.inherited_fields import inheriting, with_inherited
from sldb.store.edge_index.layered_compose import LayeredComposition, OuterRules, forget_layers
from sldb.store.edge_index.live_stale import ModelTypeOf
from sldb.store.edge_index.resolve import resolve_edges_reporting
from sldb.store.edge_index.shard_reading import read_store_contributions
from sldb.store.edge_index.shard_signature import shards_signature
from sldb.store.io.shard_cache import on_invalidate
from sldb.store.models import EdgeContribution, EdgeNodeRecord, EdgeRecord, ModelEdges

_COMPOSED: dict[tuple, tuple[tuple, EdgeIndex, list]] = {}
_LAYERED: dict[tuple, LayeredComposition] = {}
_RULES = OuterRules(qualify, composition_resolved, anchors.SUFFIX, anchors.field_states, anchors.nodes_current, anchors.store_classes, anchors.class_key, anchors.anchor_fields)


def compose_edge_index(store_path: Path, include_linked: bool = True, exclude_tags: Iterable[str] = (), model_type_of: ModelTypeOf | None = None) -> EdgeIndex:
    """The store's edge index, read from its shards (never rebuilt here).

    Args:
        store_path: The store's `.sldb` directory.
        include_linked: Also read the linked stores' indexes, their ids qualified by name.
        exclude_tags: Documents carrying one of these tags are left out (their nodes, their
            sections, their edges); the index itself holds everything.
        model_type_of: Loads a model class (`(model_ref, project_root) -> class | None`), so
            `stale` also names documents built under another contract of their model, and a
            document node's payload gains `<field>__anchor_state` for each of its model's
            `__doc_anchors__` (GO07: on copies, never in a shard; without it, none), and
            `<field>__effective` for each field its model's `__inherits__` names (`inherited_fields`).

    Returns:
        The composed index; shared between callers, so treat it as read-only. Its `stale` is
        checked on every call against the files on disk (`live_stale`), not only the shards.
    """
    stores = federated_stores(Path(store_path), include_linked)
    key = (str(stores[0][0]), include_linked, frozenset(exclude_tags), model_type_of)
    signature = tuple(shards_signature(path) for path, _ in stores)
    hit = _COMPOSED.get(key)
    if hit is None or hit[0] != signature:
        hit = _composed_once(key, signature, stores, include_linked, model_type_of)
    return with_live_stale(hit[1], stores, hit[2], model_type_of)


def _composed_once(key: tuple, signature: tuple, stores: list, include_linked: bool, model_type_of: ModelTypeOf | None) -> tuple:
    """Composed under the key's lock, looked up again inside: a caller that waited for another's
    composition of these very shards takes it instead of composing its own."""
    with compose_lock(key):
        hit = _COMPOSED.get(key)
        if hit is None or hit[0] != signature:
            hit = _COMPOSED[key] = (signature, *_read(key, signature, stores, include_linked, model_type_of))
        return hit


def _read(key: tuple, signature: tuple, stores: list, include_linked: bool, model_type_of: ModelTypeOf | None) -> tuple[EdgeIndex, list]:
    """(index, facts): the kept composition brought current; else, in a one-shot process, the
    one kept on disk; else composed now (and, in a one-shot process, kept on disk)."""
    layered = _LAYERED.get(key)
    one_shot = current() is None
    if layered is None and one_shot and (found := read_from_disk(stores, include_linked, key[2], model_type_of)) is not None:
        return found
    if layered is None or layered.stores != stores:
        layered = _LAYERED[key] = LayeredComposition(stores, key[2], model_type_of, _RULES)
    found = (layered.compose(signature), layered.facts())
    if one_shot:
        save_to_disk(stores, include_linked, key[2], model_type_of, *found)
    return found


def invalidate_composed_edge_indexes() -> None:
    """Forget every composed index (tests, a caller that rewrote shards by hand, a rollback:
    `shard_cache.invalidate_shard_cache` calls it, since a rolled-back generation hands out
    the same revs again)."""
    _COMPOSED.clear()
    _LAYERED.clear()
    forget_layers()


on_invalidate(invalidate_composed_edge_indexes)


def compose_from_scratch(stores: list[tuple[Path, str | None]], exclude_tags: frozenset[str], model_type_of: ModelTypeOf | None) -> EdgeIndex:
    """The composition read whole from the shards, with nothing kept: the reference the kept
    composition (`layered_compose`) is held equal to."""
    return _compose(stores, exclude_tags, model_type_of)


def _compose(stores: list[tuple[Path, str | None]], exclude_tags: frozenset[str], model_type_of: ModelTypeOf | None) -> EdgeIndex:
    nodes: dict[str, EdgeNodeRecord] = {}
    edges: list[EdgeRecord] = []
    stale: list[str] = []
    fields: dict[str, list[str]] = {}
    for path, name in stores:
        stale += _merge_store(path, name, exclude_tags, nodes, edges, fields)
    nodes = with_anchor_states(nodes, [path for path, _ in stores], model_type_of, fields)
    if model_type_of is not None:
        nodes = with_inherited(nodes, inheriting(nodes, anchors.store_classes([path for path, _ in stores], model_type_of), anchors.class_key), fields)
    kept, problems, unresolved = resolve_edges_reporting(nodes, resolve_composition_edges(nodes, edges))
    return EdgeIndex(nodes=nodes, edges=kept, problems=problems, stale=stale, unresolved_references=unresolved, payload_fields=fields)


def _merge_store(path: Path, name: str | None, exclude_tags: frozenset[str], nodes: dict, edges: list[EdgeRecord], fields: dict[str, list[str]]) -> list[str]:
    parts, stale_here = read_store_contributions(path, exclude_tags)
    for part in parts:
        if isinstance(part, ModelEdges):
            fields.setdefault(part.model_name, part.projected_fields)
    _merge((qualify(p, name) for p in parts), nodes, edges, _source(path))
    return [f"{name}:{export_id}" if name else export_id for export_id in stale_here]


def _merge(parts: Iterable[EdgeContribution], nodes: dict[str, EdgeNodeRecord], edges: list[EdgeRecord], source: dict) -> None:
    for part in parts:
        edges += part.edges
        for node in part.nodes:
            nodes.setdefault(node.id, _stamped(node, source))


def _stamped(node: EdgeNodeRecord, source: dict) -> EdgeNodeRecord:
    return node.model_copy(update={"facets": {**node.facets, "source": source}})


def _source(store_path: Path) -> dict:
    return {"generated_from": "sldb.store.edge_index", "store_path": str(store_path)}
