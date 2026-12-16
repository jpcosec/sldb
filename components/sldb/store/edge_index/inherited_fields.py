"""Fields a document inherits from the documents it names (`__inherits__`): computed when the index
is composed and added to the payload as `<field>__effective`, on copies, never written to a shard
(the way `doc_anchor_states` adds `__anchor_state`). Conditions, rules and views read the
effective value by that name; the document keeps only its own.

What a model declares is `model_inherits` (one field: `inherited_field`); the values a
document inherits are `inherited_resolver.InheritedResolver`.
"""

from __future__ import annotations

from typing import Any, Callable

from sldb.store.edge_index.inherited_field import InheritedField  # noqa: F401 - re-exported
from sldb.store.edge_index.inherited_resolver import InheritedResolver
from sldb.store.edge_index.node_id_parts import is_document
from sldb.store.edge_index.model_inherits import Inherits
from sldb.store.models import EdgeNodeRecord

SUFFIX = "__effective"
MODES = ("union", "first")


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
    fields = [_checked_field(model_type, name, spec, names) for name, spec in (declared.get("fields") or {}).items()]
    return Inherits(source, tuple(fields))


def _checked_field(model_type: Any, name: str, spec: Any, names: set) -> InheritedField:
    """One declared field, checked (`spec` a mode, or `{mode, when}`); `ValueError` when wrong."""
    mode, when = (spec, None) if isinstance(spec, str) else (spec.get("mode"), spec.get("when"))
    if name not in names or mode not in MODES or (when is not None and when not in names):
        raise ValueError(f"{model_type.__name__}.__inherits__: field {name!r} needs a field of the model, a mode in {MODES} and an optional 'when' field")
    return InheritedField(name, mode, when)


def inheriting(nodes: dict[str, EdgeNodeRecord], classes: dict, class_key: Callable[[EdgeNodeRecord], Any]) -> dict[str, Inherits]:
    """node id -> `__inherits__` of every document node whose class declares one (`classes` and
    `class_key` as `doc_anchor_states` builds them); a class read once."""
    known: dict[Any, Inherits | None] = {}
    found: dict[str, Inherits] = {}
    for node_id, node in nodes.items():
        _note_inheriting(node_id, node, classes, class_key, known, found)
    return found


def _note_inheriting(node_id: str, node: EdgeNodeRecord, classes: dict, class_key: Callable, known: dict, found: dict) -> None:
    """One node's checked `__inherits__` into `found`, reading its class once (`known`)."""
    if not is_document(node_id):
        return
    cls = classes.get(class_key(node))
    if cls not in known:
        known[cls] = _checked(cls)
    if known[cls] is not None:
        found[node_id] = known[cls]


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
    resolver = InheritedResolver(nodes, inherits)
    out = dict(nodes)
    for node_id, declared in inherits.items():
        node = nodes[node_id]
        values = resolver.effective(node_id, ())
        out[node_id] = node.model_copy(update={"payload": {**node.payload, **{f.name + SUFFIX: values[f.name] for f in declared.fields}}})
        fields[node.node_type] = sorted(set(fields.get(node.node_type) or []) | {f.name + SUFFIX for f in declared.fields})
    return out
