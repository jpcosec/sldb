"""Escaneo de formas de payload para decidir qué compila a SPARQL."""

from __future__ import annotations

from typing import Any

from sldb.store.edge_index.node_ids import kind


def _payloads(index: Any, projection: dict[str, dict[str, Any] | None] | None) -> list[Any]:
    payloads = list((projection or {}).values())
    if index is not None and projection is None:
        payloads = [n.payload for n in index.nodes.values() if kind(n.id) == "document"]
    return payloads


def scan_payload_shapes(index: Any, projection: dict[str, dict[str, Any] | None] | None) -> tuple[frozenset[str], frozenset[str]]:
    """`(campos lista, campos cuyo `__anchor_state` es lista)` en los payloads."""
    list_fields: set[str] = set()
    list_anchors: set[str] = set()
    for payload in _payloads(index, projection):
        for key, value in (payload or {}).items():
            if isinstance(value, list):
                list_fields.add(key)
                if key.endswith("__anchor_state"):
                    list_anchors.add(key.removesuffix("__anchor_state"))
    return frozenset(list_fields), frozenset(list_anchors)


def is_pure_model_conjunction(ast: tuple) -> bool:
    """Si el AST es una conjunción de hojas `model` (lo que SPARQL resuelve directo)."""
    if ast[0] == "and":
        return is_pure_model_conjunction(ast[2]) and is_pure_model_conjunction(ast[3])
    return ast[0] == "leaf" and ast[2] == "model"
