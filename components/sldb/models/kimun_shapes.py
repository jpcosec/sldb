"""Las SHACL `NodeShape` del paquete Kimun: las cláusulas de propiedad de cada modelo."""

from __future__ import annotations

from typing import Any, get_origin

from sldb.models.kimun_clojure_text import clojure_string, sanitize_symbol
from sldb.models.kimun_type_mapping import enum_choices, unwrap_optional, xsd_datatype
from sldb.models.structured_doc import StructuredNLDoc


def _cardinality_clauses(finfo: Any) -> list[str]:
    """`sh/minCount 1` si el campo es requerido y no nullable; `sh/maxCount 1` si no es una colección."""
    clauses = []
    _, nullable = unwrap_optional(finfo.annotation)
    if finfo.is_required() and not nullable:
        clauses.append("sh/minCount 1")
    if get_origin(finfo.annotation) not in (list, set, tuple):
        clauses.append("sh/maxCount 1")
    return clauses


def _target_clause(fname: str, finfo: Any, context: str, ref_models: dict, model_names: set[str]) -> str | None:
    """`sh/class` del modelo apuntado si hay uno solo conocido; si no, el `sh/datatype` del campo."""
    target_models = ref_models.get(fname) or []
    if len(target_models) == 1 and target_models[0] in model_names:
        return f"sh/class {context}/{target_models[0]}"
    dt = xsd_datatype(finfo.annotation)
    return f"sh/datatype {dt}" if dt else None


def _property_clause(fname: str, finfo: Any, context: str, ref_models: dict, model_names: set[str]) -> str:
    """La cláusula `sh/property` de un campo: path, cardinalidad, clase o datatype destino y elecciones cerradas."""
    clauses = [f"sh/path {context}/{sanitize_symbol(fname)}", *_cardinality_clauses(finfo)]
    if target := _target_clause(fname, finfo, context, ref_models, model_names):
        clauses.append(target)
    if choices := enum_choices(finfo.annotation):
        clauses.append("sh/in [" + " ".join(clojure_string(c) for c in choices) + "]")
    return "{" + " ".join(clauses) + "}"


def _shape_form(cls: type[StructuredNLDoc], context: str, model_names: set[str]) -> list[str]:
    """La `NodeShape` de un modelo: su clase destino y una cláusula por campo declarado."""
    csym = f"{context}/{cls.__name__}"
    ref_models = getattr(cls, "__reference_models__", None) or {}
    props = [_property_clause(f, cls.model_fields[f], context, ref_models, model_names) for f in sorted(cls.model_fields.keys())]
    lines = [f"(sh/NodeShape {context}/{cls.__name__}Shape", f"  {{sh/targetClass {csym}"]
    lines.append("   sh/property [" + "\n                ".join(props) + "]})" if props else "   sh/property []})")
    return lines


def shape_forms(ordered: list, context: str) -> list[str]:
    """Las `NodeShape` de todos los modelos, en el orden de la jerarquía ya ordenada."""
    model_names = {c.__name__ for c in ordered}
    lines: list[str] = []
    for cls in ordered:
        lines.extend(_shape_form(cls, context, model_names))
    return lines
