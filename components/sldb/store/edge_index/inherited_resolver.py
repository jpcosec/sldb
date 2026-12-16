"""Parents by name within a store, and each document's effective (inherited) values, once."""

from __future__ import annotations

from typing import Any

from sldb.store.edge_index.inherited_field import InheritedField
from sldb.store.edge_index.model_inherits import Inherits
from sldb.store.models import EdgeNodeRecord
from sldb.store.edge_index.node_id_parts import export_of
from sldb.store.edge_index.node_ids import doc_node_id



class InheritedResolver:
    """Parents by name within a store, and each document's effective values, computed once."""

    def __init__(self, nodes: dict[str, EdgeNodeRecord], inherits: dict[str, Inherits]) -> None:
        self.nodes, self.inherits = nodes, inherits
        self.by_name: dict[tuple[str, str], list[str]] = {}
        for node_id in inherits:
            prefix, export_id = _split(node_id)
            self.by_name.setdefault((prefix, export_id.partition(":")[2]), []).append(node_id)
        self.done: dict[str, dict[str, Any]] = {}

    def parents(self, node_id: str) -> list[str]:
        prefix, _ = _split(node_id)
        value = self.nodes[node_id].payload.get(self.inherits[node_id].source)
        found: list[str] = []
        for item in value if isinstance(value, list) else [value]:
            for parent in self._named(prefix, str(item or "").strip()):
                if parent not in found and parent != node_id:
                    found.append(parent)
        return found

    def _named(self, prefix: str, value: str) -> list[str]:
        if not value:
            return []
        if ":" in value:
            candidate = doc_node_id(prefix + value)
            return [candidate] if candidate in self.inherits else []
        named = self.by_name.get((prefix, value), [])
        return named if len(named) == 1 else []

    def effective(self, node_id: str, stack: tuple[str, ...]) -> dict[str, Any]:
        if node_id in self.done:
            return self.done[node_id]
        payload = self.nodes[node_id].payload
        parents = [self.effective(p, (*stack, node_id)) for p in self.parents(node_id) if p not in stack and p != node_id]
        values = {f.name: _value(f, payload, parents) for f in self.inherits[node_id].fields}
        if not stack or not any(p in stack for p in self.parents(node_id)):
            self.done[node_id] = values
        return values


def _value(field: InheritedField, payload: dict[str, Any], parents: list[dict[str, Any]]) -> Any:
    own = payload.get(field.name)
    if field.when is not None and not payload.get(field.when):
        return _as_list(own) if field.mode == "union" else own
    if field.mode == "union":
        return _union_value(field, own, parents)
    if _filled(own):
        return own
    return next((p[field.name] for p in parents if _filled(p.get(field.name))), own)


def _union_value(field: InheritedField, own: Any, parents: list[dict[str, Any]]) -> list[Any]:
    """The parents' effective values in order, then its own, without duplicates."""
    merged: list[Any] = []
    for values in [*(p.get(field.name) for p in parents), own]:
        merged += [v for v in _as_list(values) if v not in merged]
    return merged


def _as_list(value: Any) -> list[Any]:
    if value is None or value == "":
        return []
    return list(value) if isinstance(value, (list, tuple)) else [value]


def _filled(value: Any) -> bool:
    return value not in (None, "", [], {})


def _split(node_id: str) -> tuple[str, str]:
    """(`store:` prefix or "", export id) of a document node id."""
    export_id = export_of(node_id)
    head, _, rest = export_id.partition(":")
    if ":" in rest:  # `store:Model:name`
        return head + ":", rest
    return "", export_id
