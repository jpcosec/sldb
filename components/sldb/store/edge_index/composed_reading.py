"""How `compose_edge_index` presents its index: with the documents a file edited from outside
left stale named too, checked on every read. The index itself is composed in memory from the
shards and never kept on disk (docs/architecture/composed-and-dirty-in-sqlite.md)."""

from __future__ import annotations

from pathlib import Path

from sldb.store.edge_index.edge_index import EdgeIndex
from sldb.store.edge_index.live_stale import ModelTypeOf, stale_of_facts
from sldb.ports.process_caches import register_process_cache
from sldb.ports.bounded_cache import BoundedCache

Stores = list[tuple[Path, str | None]]


def with_live_stale(index: EdgeIndex, stores: Stores, facts: list, model_type_of: ModelTypeOf | None) -> EdgeIndex:
    """`index` with the documents stale since it was kept named in `stale` too (see `_copy_with_stale`)."""
    extra = _extra_stale(index, stores, facts, model_type_of)
    return index if not extra else _copy_with_stale(index, extra)


def _extra_stale(index: EdgeIndex, stores: Stores, facts: list, model_type_of: ModelTypeOf | None) -> list[str]:
    """The stale ids `live_stale` finds now that `index.stale` does not already name."""
    moved = [f"{name}:{e}" if name else e for (path, name), f in zip(stores, facts) for e in stale_of_facts(path, f, model_type_of)]
    known = set(index.stale)
    return [e for e in dict.fromkeys(moved) if e not in known]


def _copy_with_stale(index: EdgeIndex, extra: list[str]) -> EdgeIndex:
    """A copy of the kept `index` naming `extra` stale too, sharing its adjacency maps.

    The same extra on the same kept index is the same copy: a reader that memoizes on the
    index it got (`rule_graph`, a view's shared rules) keeps its work from one read to the next.
    """
    hit = _COPIES.get(id(index))
    if hit is not None and hit[0] is index and hit[1] == extra:
        return hit[2]
    return _fresh_copy(index, extra)


def _fresh_copy(index: EdgeIndex, extra: list[str]) -> EdgeIndex:
    """The copy `_copy_with_stale` hands out (and keeps) for a first-seen `extra`."""
    # Same edges, more `stale`: the copy shares the kept index's adjacency (built once, on the
    # kept index), so a store whose files moved behind sldb's back does not pay a rebuild of
    # every node's edge lists on each read (a board over linked stores: ~300k edges).
    index._ensure_maps()
    copy = index.model_copy(update={"stale": index.stale + extra})
    copy.use_maps(index._out, index._in)
    _COPIES[id(index)] = (index, extra, copy)
    return copy


#: id(kept index) -> (kept index, extra stale, the copy handed out for them).
_COPIES = register_process_cache("store.edge_index.composed_reading._COPIES", BoundedCache(max_entries=16), clear_all_for_store=True)
