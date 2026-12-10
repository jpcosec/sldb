"""Fields a document inherits from the documents it names (`__inherits__`): computed when the index
is composed and added to the payload as `<field>__effective`, on copies, never written to a shard
(the way `doc_anchor_states` adds `__anchor_state`). Conditions, rules and views read the
effective value by that name; the document keeps only its own.

A model declares

    __inherits__ = {"from": "inherits_from",
                    "fields": {"references": "union", "done_when": {"mode": "first", "when": "inherit_acceptance"}}}

`from` is a field holding the parents (an id, a list of ids, or `Model:name`); a parent is a
document whose model also declares `__inherits__`, in the same store. Each inherited field has a
mode: `union` (a list: the parents' effective values in order, then its own, without
duplicates) or `first` (its own value when not empty, else the first parent's effective value
that is not). `when` names a field of the document: while it is empty or false the document
keeps its own value for that field. A parent already on the way down (a cycle) is skipped.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

from sldb.store.models import EdgeNodeRecord

SUFFIX = "__effective"
DOC_PREFIX = "sldb://document/"
MODES = ("union", "first")


@dataclass(frozen=True)
class InheritedField:
    name: str
    mode: str
    when: str | None


@dataclass(frozen=True)
class Inherits:
    """A model's `__inherits__`, checked."""

    source: str
    fields: tuple[InheritedField, ...]


def inherits_of(model_type: Any | None) -> Inherits | None:
    """The class's `__inherits__`, checked; None when it declares none (or there is no class).

    Raises:
        ValueError: `from` or a field is not a field of the model, or a mode is not `union` or `first`.
    """
    declared = getattr(model_type, "__inherits__", None) if model_type is not None else None
    if not declared:
        return None
    names = set(getattr(model_type, "model_fields", {}) or {})
    source = declared.get("from")
    if source not in names:
        raise ValueError(f"{model_type.__name__}.__inherits__: 'from' must name a field of the model, not {source!r}")
    fields = []
    for name, spec in (declared.get("fields") or {}).items():
        mode, when = (spec, None) if isinstance(spec, str) else (spec.get("mode"), spec.get("when"))
        if name not in names or mode not in MODES or (when is not None and when not in names):
            raise ValueError(f"{model_type.__name__}.__inherits__: field {name!r} needs a field of the model, a mode in {MODES} and an optional 'when' field")
        fields.append(InheritedField(name, mode, when))
    return Inherits(source, tuple(fields))


def inheriting(nodes: dict[str, EdgeNodeRecord], classes: dict, class_key: Callable[[EdgeNodeRecord], Any]) -> dict[str, Inherits]:
    """node id -> `__inherits__` of every document node whose class declares one (`classes` and
    `class_key` as `doc_anchor_states` builds them); a class read once."""
    known: dict[Any, Inherits | None] = {}
    found: dict[str, Inherits] = {}
    for node_id, node in nodes.items():
        if not node_id.startswith(DOC_PREFIX):
            continue
        cls = classes.get(class_key(node))
        if cls not in known:
            known[cls] = _checked(cls)
        if known[cls] is not None:
            found[node_id] = known[cls]
    return found


def _checked(cls: Any) -> Inherits | None:
    """`inherits_of`, None for a declaration registration would refuse (a class loaded some other way)."""
    try:
        return inherits_of(cls)
    except ValueError:
        return None


def with_inherited(nodes: dict[str, EdgeNodeRecord], inherits: dict[str, Inherits], fields: dict[str, list[str]]) -> dict[str, EdgeNodeRecord]:
    """`nodes` with `<field>__effective` on copies of the inheriting documents' nodes (`inherits`:
    node id -> its model's declaration); `fields` (the projected names per model) gains them."""
    if not inherits:
        return nodes
    resolver = _Resolver(nodes, inherits)
    out = dict(nodes)
    for node_id, declared in inherits.items():
        node = nodes[node_id]
        values = resolver.effective(node_id, ())
        out[node_id] = node.model_copy(update={"payload": {**node.payload, **{f.name + SUFFIX: values[f.name] for f in declared.fields}}})
        fields[node.node_type] = sorted(set(fields.get(node.node_type) or []) | {f.name + SUFFIX for f in declared.fields})
    return out


class _Resolver:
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
            candidate = DOC_PREFIX + prefix + value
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
        merged: list[Any] = []
        for values in [*(p.get(field.name) for p in parents), own]:
            merged += [v for v in _as_list(values) if v not in merged]
        return merged
    if _filled(own):
        return own
    return next((p[field.name] for p in parents if _filled(p.get(field.name))), own)


def _as_list(value: Any) -> list[Any]:
    if value is None or value == "":
        return []
    return list(value) if isinstance(value, (list, tuple)) else [value]


def _filled(value: Any) -> bool:
    return value not in (None, "", [], {})


def _split(node_id: str) -> tuple[str, str]:
    """(`store:` prefix or "", export id) of a document node id."""
    export_id = node_id.removeprefix(DOC_PREFIX)
    head, _, rest = export_id.partition(":")
    if ":" in rest:  # `store:Model:name`
        return head + ":", rest
    return "", export_id
