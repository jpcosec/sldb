"""A model's `__inherits__`, checked: what it declares and how each field is inherited.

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

from sldb.store.edge_index.inherited_field import InheritedField


@dataclass(frozen=True)
class Inherits:
    """A model's `__inherits__`, checked."""

    source: str
    fields: tuple[InheritedField, ...]
