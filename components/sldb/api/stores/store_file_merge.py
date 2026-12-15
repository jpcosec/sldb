"""Merge two parsed versions of a store file: `store_index.yaml` (its lists by name) and
`.sldb/store.yaml` (the `include` rules by model, without repeating a path; links, models and
predicates by name). Everything else is the current branch's. Hashes are not merged here: they
are derived, and `sldb stores rebuild-index` recomputes them from the shards.

`store.yaml` can also merge three-way against the base version both sides started from: an
entry (path, link, model or predicate) that was in the base and that either side removed does
not come back because the other side still has it; entries either side added do appear. Without
a base the merge is the plain two-way union."""

from __future__ import annotations

from typing import Any

from sldb.api.stores.conflict_sides import union_by
from sldb.api.stores.include_merge import merge_includes

INDEX_LISTS = ("stores", "models", "predicates")


def merge_index_data(ours: dict[str, Any], theirs: dict[str, Any]) -> dict[str, Any]:
    """`ours` with the stores, models and predicates only `theirs` registered."""
    merged = dict(ours)
    for key in INDEX_LISTS:
        merged[key] = union_by(ours.get(key) or [], theirs.get(key) or [], "name")
    return merged


def merge_declaration_data(ours: dict[str, Any], theirs: dict[str, Any], base: dict[str, Any] | None = None) -> dict[str, Any]:
    """`ours` with what only `theirs` declares: links, models, predicates and include rules.

    With `base`, entries either side removed from the base stay removed; without it, the
    two-way union joins both sides."""
    merged = dict(ours)
    for key in ("links", "models"):
        merged[key] = _merged_named(key, ours, theirs, base)
    merged["predicates"] = _merged_predicates(ours, theirs, base)
    base_include = (base.get("include") or []) if base is not None else None
    merged["include"] = merge_includes(ours.get("include") or [], theirs.get("include") or [], base_include)
    return {k: v for k, v in merged.items() if v or k in ours}


def _removed_names(base: list[Any], ours: list[Any], theirs: list[Any]) -> set[Any]:
    """Names in `base` that `ours` or `theirs` no longer has."""
    base_names = {_key(item, "name") for item in base}
    return (base_names - {_key(item, "name") for item in ours}) | (base_names - {_key(item, "name") for item in theirs})


def _without_removed(items: list[Any], removed: set[Any]) -> list[Any]:
    return [item for item in items if _key(item, "name") not in removed]


def _removed_keys(base: dict, ours: dict, theirs: dict) -> set[Any]:
    return (set(base) - set(ours)) | (set(base) - set(theirs))


def _key(item: Any, key: str) -> Any:
    return item.get(key) if isinstance(item, dict) else item


def _merged_named(key: str, ours: dict[str, Any], theirs: dict[str, Any], base: dict[str, Any] | None) -> list[Any]:
    """The `links` or `models` of both sides joined by name, without what either side removed from `base`."""
    ours_list, theirs_list = ours.get(key) or [], theirs.get(key) or []
    if base is None:
        return union_by(ours_list, theirs_list, "name")
    removed = _removed_names(base.get(key) or [], ours_list, theirs_list)
    return union_by(_without_removed(ours_list, removed), _without_removed(theirs_list, removed), "name")


def _merged_predicates(ours: dict[str, Any], theirs: dict[str, Any], base: dict[str, Any] | None) -> dict[str, Any]:
    """Both sides' predicates (ours win), without what either side removed from `base`."""
    predicates = {**(theirs.get("predicates") or {}), **(ours.get("predicates") or {})}
    if base is None:
        return predicates
    removed = _removed_keys(base.get("predicates") or {}, ours.get("predicates") or {}, theirs.get("predicates") or {})
    return {k: v for k, v in predicates.items() if k not in removed}


