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
        ours_list, theirs_list = ours.get(key) or [], theirs.get(key) or []
        if base is None:
            merged[key] = union_by(ours_list, theirs_list, "name")
        else:
            removed = _removed_names(base.get(key) or [], ours_list, theirs_list)
            merged[key] = union_by(_without_removed(ours_list, removed), _without_removed(theirs_list, removed), "name")
    predicates = {**(theirs.get("predicates") or {}), **(ours.get("predicates") or {})}
    if base is not None:
        removed = _removed_keys(base.get("predicates") or {}, ours.get("predicates") or {}, theirs.get("predicates") or {})
        predicates = {k: v for k, v in predicates.items() if k not in removed}
    merged["predicates"] = predicates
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


def merge_includes(ours: list[dict], theirs: list[dict], base: list[dict] | None = None) -> list[dict]:
    """Each rule of `theirs` added to `ours`: a glob ours already has is skipped, paths join the
    model's path rule of ours (only the ones it does not name yet), anything else is appended.

    With `base`, a path (per model) or a non-paths rule that was in the base and that either
    side removed stays removed; without it, the two-way union joins both sides."""
    if base is None:
        rules = [dict(rule, paths=list(rule["paths"])) if "paths" in rule else dict(rule) for rule in ours]
        for rule in theirs:
            _merge_rule(rules, rule)
        return rules
    removed_paths = _removed_paths(base, ours, theirs)
    removed_rules = [rule for rule in base if "paths" not in rule and (rule not in ours or rule not in theirs)]
    rules = []
    for rule in ours:
        if "paths" in rule:
            kept = [p for p in rule["paths"] if (rule.get("model"), _path_of(p)) not in removed_paths]
            rules.append(dict(rule, paths=list(kept)))
        elif rule not in removed_rules:
            rules.append(dict(rule))
    for rule in theirs:
        if "paths" in rule:
            kept = [p for p in rule["paths"] if (rule.get("model"), _path_of(p)) not in removed_paths]
            if kept:
                _merge_rule(rules, dict(rule, paths=kept))
        elif rule not in removed_rules and rule not in rules:
            rules.append(dict(rule))
    return rules


def _removed_paths(base: list[dict], ours: list[dict], theirs: list[dict]) -> set[tuple[Any, Any]]:
    """`(model, path)` pairs in `base` that `ours` or `theirs` no longer names."""
    def named(rules: list[dict]) -> set[tuple[Any, Any]]:
        return {(rule.get("model"), _path_of(p)) for rule in rules if "paths" in rule for p in rule["paths"]}

    base_paths = named(base)
    return (base_paths - named(ours)) | (base_paths - named(theirs))


def _merge_rule(rules: list[dict], rule: dict) -> None:
    if "paths" in rule:
        target = next((r for r in rules if r.get("model") == rule.get("model") and "paths" in r), None)
        if target is not None:
            named = {_path_of(p) for p in target["paths"]}
            target["paths"].extend(p for p in rule["paths"] if _path_of(p) not in named)
            return
    if rule not in rules:
        rules.append(dict(rule))


def _path_of(item: Any) -> str:
    return item.get("path") if isinstance(item, dict) else item
