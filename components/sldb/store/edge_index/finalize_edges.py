"""What composing does to merged edges, every rule in order, slice by slice."""

from __future__ import annotations

from typing import Any, Callable

from sldb.store.edge_index.edge_adjacency import adjacency
from sldb.store.edge_index.finalized_contribution import Finalized
from sldb.store.edge_index.recording_map import RecordingMap
from sldb.store.edge_index.resolve import resolved_with
from sldb.store.edge_index.resolve_context import ResolveContext
from sldb.store.models import EdgeNodeRecord, EdgeRecord


def finalize_edges(ctx: ResolveContext, edges: list[EdgeRecord], composes: Callable) -> tuple[list[EdgeRecord], list[str], list[Any]]:
    """What composing does to merged edges, every rule in order: `composes` targets
    (`composition_targets.composition_resolved`), then `resolve.resolved_with`; edge by edge,
    so a slice at a time."""
    return resolved_with(ctx, [composes(e, ctx.owners) for e in edges])


def finalized_of(ctx: ResolveContext, edges: list[EdgeRecord], composes: Callable) -> Finalized:
    """One contribution finalized, remembering the node ids and owner paths the rules read."""
    nodes, owners = RecordingMap(ctx.nodes), RecordingMap(ctx.owners)
    kept, problems, unresolved = finalize_edges(ResolveContext(nodes, owners, ctx.relation_types, ctx.moved, ctx.models), edges, composes)
    return Finalized(edges, kept, problems, unresolved, frozenset(nodes.seen), frozenset(owners.seen), *adjacency(kept))


def delta_of(before: dict[str, EdgeNodeRecord], after: dict[str, EdgeNodeRecord]) -> set[str]:
    """Ids whose winning node is new, gone, or another object than before."""
    delta = {key for key, node in after.items() if before.get(key) is not node}
    delta.update(key for key in before if key not in after)
    return delta


def finalize_parts(parts, finals: dict, ctx: ResolveContext, delta: set[str], paths: set[str], whole: bool, composes: Callable) -> dict:
    """Each part's `Finalized`: the known one while its edges are the same object and nothing
    it read (an id of `delta`, a path of `paths`) moved — every one when `whole`."""
    result: dict[tuple, Finalized] = {}
    for i, part in parts:
        known = finals.get((i, part.key))
        if whole or known is None or known.edges is not part.edges or not known.ids.isdisjoint(delta) or not known.paths.isdisjoint(paths):
            known = finalized_of(ctx, part.edges, composes)
        result[(i, part.key)] = known
    return result
