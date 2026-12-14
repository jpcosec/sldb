"""Merging the `include` rules of two sides of `store.yaml` (`merge_declaration_data`): paths join
the model's path rule, globs already there are skipped, and with a base what either side removed
stays removed."""

from __future__ import annotations

from typing import Any


def merge_includes(ours: list[dict], theirs: list[dict], base: list[dict] | None = None) -> list[dict]:
    """Each rule of `theirs` added to `ours`: a glob ours already has is skipped, paths join the
    model's path rule of ours (only the ones it does not name yet), anything else is appended.

    With `base`, a path (per model) or a non-paths rule that was in the base and that either
    side removed stays removed; without it, the two-way union joins both sides."""
    if base is None:
        return _two_way(ours, theirs)
    removed_paths = _removed_paths(base, ours, theirs)
    removed_rules = [rule for rule in base if "paths" not in rule and (rule not in ours or rule not in theirs)]
    rules = [_kept(rule, removed_paths) if "paths" in rule else dict(rule) for rule in ours if "paths" in rule or rule not in removed_rules]
    for rule in theirs:
        _merge_theirs(rules, rule, removed_paths, removed_rules)
    return rules


def _merge_theirs(rules: list[dict], rule: dict, removed_paths: set, removed_rules: list[dict]) -> None:
    """Add one rule of `theirs` to `rules`, without what either side removed from the base."""
    if "paths" in rule:
        kept = _kept(rule, removed_paths)
        if kept["paths"]:
            _merge_rule(rules, kept)
    elif rule not in removed_rules and rule not in rules:
        rules.append(dict(rule))


def _kept(rule: dict, removed_paths: set) -> dict:
    """A copy of a paths rule without the paths either side removed from the base."""
    return dict(rule, paths=[p for p in rule["paths"] if (rule.get("model"), _path_of(p)) not in removed_paths])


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


def _two_way(ours: list[dict], theirs: list[dict]) -> list[dict]:
    """Both sides' include rules joined, with no base to say what was removed."""
    rules = [dict(rule, paths=list(rule["paths"])) if "paths" in rule else dict(rule) for rule in ours]
    for rule in theirs:
        _merge_rule(rules, rule)
    return rules
