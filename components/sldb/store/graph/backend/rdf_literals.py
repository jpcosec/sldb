"""Literales y aplanado de payloads para la proyección RDF."""

from __future__ import annotations

from typing import Any

from sldb.store.graph.backend.rdf_vocab import XSD_NS


def to_literal(ox: Any, value: Any) -> Any:
    """Un escalar de Python como `pyoxigraph.Literal` tipado."""
    if isinstance(value, bool):
        return ox.Literal("true" if value else "false", datatype=ox.NamedNode(f"{XSD_NS}boolean"))
    if isinstance(value, int):
        return ox.Literal(str(value), datatype=ox.NamedNode(f"{XSD_NS}integer"))
    if isinstance(value, float):
        return ox.Literal(str(value), datatype=ox.NamedNode(f"{XSD_NS}double"))
    return ox.Literal(str(value))


def flatten_payload(payload: dict[str, Any], prefix: str = "") -> list[tuple[str, Any]]:
    """Aplana dicts anidados (`a.b`) para proyectar predicados; salta `None`."""
    items: list[tuple[str, Any]] = []
    for key, value in payload.items():
        if value is None:
            continue
        full = f"{prefix}{key}"
        items.extend(flatten_payload(value, f"{full}.")) if isinstance(value, dict) else items.append((full, value))
    return items


def reference_fields(edges: Any, unresolved: Any = ()) -> set[str]:
    """Campos declarados como referencia, desde aristas `references` y sin resolver."""
    fields = {e.metadata.get("field") for e in edges if e.relation == "references" and e.metadata.get("field")}
    fields |= {u.field for u in unresolved if getattr(u, "field", None)}
    return fields
