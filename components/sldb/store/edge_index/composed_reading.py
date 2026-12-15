"""How `compose_edge_index` gets its index in a process that has none (H11): the one an earlier
process kept on disk (`composed_disk`), else composed from the shards and kept; and the
documents a file edited from outside left stale, checked on every read."""

from __future__ import annotations

from pathlib import Path

from sldb.store.edge_index.composed_disk import disk_key, load_composed, save_composed
from sldb.store.edge_index.edge_index import EdgeIndex
from sldb.store.edge_index.live_stale import ModelTypeOf, stale_of_facts
from sldb.ports.process_caches import register_process_cache
from sldb.ports.bounded_cache import BoundedCache

Stores = list[tuple[Path, str | None]]


def read_from_disk(stores: Stores, include_linked: bool, exclude_tags: frozenset[str], model_type_of: ModelTypeOf | None) -> tuple[EdgeIndex, list] | None:
    """(index, facts) as an earlier process composed it from these very shards; None when none did."""
    found = load_composed(stores[0][0], disk_key(stores, include_linked, exclude_tags, model_type_of))
    if found is not None:
        mark_stale_dirty(found[0].stale, stores)
    return found


def save_to_disk(stores: Stores, include_linked: bool, exclude_tags: frozenset[str], model_type_of: ModelTypeOf | None, index: EdgeIndex, facts: list) -> None:
    """Keep a composed index for the next process (`composed_disk`)."""
    save_composed(stores[0][0], disk_key(stores, include_linked, exclude_tags, model_type_of), index, facts)


def mark_stale_dirty(stale: list[str], stores: Stores) -> None:
    """What reading the shards does for a stale document, done again for an index read from disk:
    the document enters the dirty set, so the next rebuild compares it."""
    from sldb.store import documents_dirty

    by_name = {name: path for path, name in stores}
    for export_id in stale:
        parts = export_id.split(":")
        link = parts[0] if len(parts) == 3 else None
        if link in by_name:
            documents_dirty.mark(by_name[link], parts[-2], parts[-1])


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
