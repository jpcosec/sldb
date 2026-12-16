"""The rules a store inherits from the stores that own its models (rules.md §3).

A model is defined once, in the store that owns it, and another store registers it as
inherited (`ModelEntry.origin` = the alias it links the owner under, `model_origin`). The
RuleDocs of that owner check its models wherever they are used: a store applies the rules of
each store it links directly and inherits a model from, read from the owner's own edge index
(the federation is not composed for it), with the same resolution as a linked view (H9): a
local rule of the same name wins.

A linked rule is `<alias>:RuleDoc:<name>` and carries `store` = the alias. It applies only to
a local document whose model, or one of its bases, the store inherits from that alias
(`owned_by`): the owner's rules about its own project's documents never reach the documents
of another package's models.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.stores.edge_reading import load_edge_index
from sldb.store.edge_index.node_ids import bare, kind
from sldb.store.io import load_store_index
from sldb.store.query import _linked_stores
from sldb.ports.process_caches import register_process_cache
from sldb.ports.bounded_cache import BoundedCache
from sldb.store.edge_index.model_lookup import document_model

RULE_MODEL = "RuleDoc"

_RULES = register_process_cache("stores.rules.linked_rules._RULES", BoundedCache(max_entries=32))


def origins(store_path: Path) -> dict[str, frozenset[str]]:
    """The models the store inherits, by the alias of the store that owns them."""
    found: dict[str, set[str]] = {}
    for entry in load_store_index(store_path, copy=False).models:
        if entry.origin:
            found.setdefault(entry.origin, set()).add(entry.name)
    return {alias: frozenset(models) for alias, models in found.items()}


def linked_rules(store_path: Path) -> list[dict[str, Any]]:
    """Every rule of the directly linked stores the store inherits a model from: its payload
    plus `id` (`<alias>:RuleDoc:<name>`), `name`, `path` (in the owner's root) and `store`."""
    owners = origins(store_path)
    found: list[dict[str, Any]] = []
    for path, alias in _linked_stores(store_path):
        if alias in owners:
            found += [{**rule, "id": f"{alias}:{rule['id']}", "store": alias} for rule in _own_rules(path)]
    return sorted(found, key=lambda rule: rule["id"])


def owned_by(graph: Any, alias: str, node: str) -> bool:
    """Whether the model of the local document `node`, or one of its bases, is one the store
    inherits from `alias`."""
    item = graph.located(node)[1]
    family = {item.get("model"), *item.get("base_models", ())}
    return bool(family & graph.origins.get(alias, frozenset()))


def _own_rules(store_path: Path) -> list[dict[str, Any]]:
    """The rules a store tracks itself (RuleDoc or a model built on it), read once per index."""
    index = load_edge_index(store_path, False)
    hit = _RULES.get(str(store_path))
    if hit is not None and hit[0] is index:
        return hit[1]
    rules = [_rule(node) for node in index.nodes.values() if kind(node.id) == "document" and _is_rule(index, node)]
    _RULES[str(store_path)] = (index, rules)
    return rules


def _is_rule(index: Any, node: Any) -> bool:
    if node.node_type == RULE_MODEL:
        return True
    record = document_model(index, node)
    return record is not None and RULE_MODEL in (record.semantics.get("base_models") or [])


def _rule(node: Any) -> dict[str, Any]:
    known = dict(node.semantics)
    export_id = bare(node.id)
    return {**node.payload, "id": export_id, "name": known.get("name") or export_id.rsplit(":", 1)[-1], "path": known.get("path", "")}
