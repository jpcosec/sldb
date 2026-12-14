"""The anchor states of a layered composition's anchoring documents, kept by what they read.

An anchoring node's states are derived from the nodes it reads (`doc_anchor_states` rules,
handed in as `outer_rules`); the derived entry is kept with the ids it read, and derived
again only when one of them moved (or, when only its stamp moved, re-stamped from the
known states). The model classes are loaded again only when a store's models moved.
"""

from __future__ import annotations

from itertools import chain
from typing import Any

from sldb.store.edge_index.merged_nodes import Merged
from sldb.store.edge_index.outer_rules import OuterRules
from sldb.store.edge_index.recording_map import RecordingMap
from sldb.store.edge_index.store_layer import StoreLayer
from sldb.store.models import EdgeNodeRecord


class LayeredAnchors:
    """One composition's anchoring: its kept entries, its class cache, its anchor fields."""

    def __init__(self, rules: OuterRules, layers: list[StoreLayer], model_type_of: Any) -> None:
        self.rules, self.layers, self.model_type_of = rules, layers, model_type_of
        self.anchors: dict[str, tuple] = {}
        self.classes: tuple[tuple, dict] = ((), {})
        self.fields: dict[Any, list[str]] = {}

    def anchored(self, merged: Merged, delta: set[str], parts) -> tuple[dict[str, EdgeNodeRecord], dict[str, list[str]]]:
        """The merged nodes with the anchoring ones derived, and the payload fields per model
        with their `__anchor_state` entries; without a model loader, the merged nodes as they are."""
        fields = self._projected_fields()
        if self.model_type_of is None:
            return merged.stamped, fields
        classes, same_classes = self.classes_map()
        updates, anchors, added = self._anchored_nodes(merged, classes, delta if same_classes else None, parts)
        nodes = {**merged.stamped, **updates}
        self.anchors = anchors
        _add_anchor_fields(fields, added)
        return nodes, fields

    def classes_map(self) -> tuple[dict, bool]:
        """(store path, model) -> class, loaded again only when a store's models moved; and
        whether it is the same as last time."""
        models = tuple(layer.models for layer in self.layers)
        if self.classes[0] == models:
            return self.classes[1], True
        self.classes = (models, self.rules.store_classes([layer.path for layer in self.layers], self.model_type_of))
        return self.classes[1], False

    def _projected_fields(self) -> dict[str, list[str]]:
        """The payload fields per model the layers project, first layer winning per model."""
        fields: dict[str, list[str]] = {}
        for model, projected in chain.from_iterable(layer.fields for layer in self.layers):
            fields.setdefault(model, projected)
        return fields

    def _anchored_nodes(self, merged: Merged, classes: dict, delta: set[str] | None, parts) -> tuple[dict, dict, dict]:
        """`(derived nodes by id, anchors by id, added suffixes by model)` over the documents."""
        updates, anchors, added = {}, {}, {}
        for _, part in parts:
            for node in part.documents:
                self._anchor_one(node, merged, classes, delta, updates, anchors, added)
        return updates, anchors, added

    def _anchor_one(self, node: EdgeNodeRecord, merged: Merged, classes: dict, delta: set[str] | None, updates: dict, anchors: dict, added: dict) -> None:
        """Derive (or reuse) one anchoring node's states into `updates`/`anchors`/`added`."""
        if merged.stamped.get(node.id) is not node:
            return
        if names := self._anchor_names(node, classes):
            anchors[node.id] = entry = self._anchor(node, names, merged, classes, delta)
            updates[node.id] = entry[3]
            added.setdefault(node.node_type, set()).update(f + self.rules.suffix for f in names)

    def _anchor(self, node: EdgeNodeRecord, names: list[str], merged: Merged, classes: dict, delta: set[str] | None) -> tuple:
        """(node as read, ids read, states, derived node, node as stamped): the known one while
        nothing it read moved, derived again from the known states when only its stamp moved."""
        read = merged.raw[node.id]
        known = self.anchors.get(node.id)
        if known is not None and delta is not None and known[0] is read and known[1].isdisjoint(delta):
            return known if known[4] is node else (read, known[1], known[2], _derived(node, known[2]), node)
        recording = RecordingMap(merged.stamped)
        store = node.semantics.get("store")
        current = self.rules.nodes_current(recording, classes, f"{store}:" if store else "")
        states = {f + self.rules.suffix: self.rules.field_states(node.payload[f], current) for f in names}
        return read, frozenset(recording.seen), states, _derived(node, states), node

    def _anchor_names(self, node: EdgeNodeRecord, classes: dict) -> list[str]:
        """The node's `__doc_anchors__` fields its payload holds (`doc_anchor_states._derived`)."""
        cls = classes.get(self.rules.class_key(node))
        if cls not in self.fields:
            self.fields[cls] = self.rules.anchor_fields(cls)
        return [f for f in self.fields[cls] if f in node.payload]


def _add_anchor_fields(fields: dict[str, list[str]], added: dict) -> None:
    """`fields` gains each model's `<anchor field>__anchor_state` names it derived."""
    for model, suffixes in added.items():
        fields[model] = sorted(set(fields.get(model) or []) | suffixes)


def _derived(node: EdgeNodeRecord, states: dict[str, Any]) -> EdgeNodeRecord:
    return node.model_copy(update={"payload": {**node.payload, **states}})
