"""Las relaciones del paquete Kimun: las de dominio y las que salen de los campos de los modelos."""

from __future__ import annotations

from typing import Iterable

from sldb.models.kimun_clojure_text import sanitize_symbol
from sldb.models.kimun_shapes import _target_clause
from sldb.models.structured_doc import StructuredNLDoc


def normalize_relation_kind(kind: str | None) -> str:
    """Normalize relation kind string to `:object`, `:datatype` or `:property`."""
    cleaned = str(kind or ":property").strip().lower().removeprefix(":")
    return f":{cleaned}" if cleaned in ("object", "datatype") else ":property"


def _merge_relation(relations: dict, sym: str, kind: str, doc: str) -> None:
    """Registra `(kind, doc)` para `sym`; si los tipos difieren queda `:property`, que kimun acepta con término o literal."""
    prev = relations.setdefault(sym, (kind, doc))
    if prev[0] != kind:
        relations[sym] = (":property", prev[1])


def _object_fields(cls: type[StructuredNLDoc]) -> set[str]:
    """Los campos de `cls` que son referencia, contención o ancla de documento: relaciones `:object`."""
    refs = set(getattr(cls, "__references__", ()) or ())
    containment = set(getattr(cls, "__containment__", {}).keys())
    doc_anchors = set(getattr(cls, "__doc_anchors__", ()) or ())
    return refs | containment | doc_anchors


def _field_kind(cls: type[StructuredNLDoc], fname: str, obj_fields: set[str], model_names: set[str]) -> str:
    """`:object` para una referencia; `:datatype` si la shape del campo lleva `sh/datatype`; si no, `:property`."""
    if fname in obj_fields:
        return ":object"
    ref_models = getattr(cls, "__reference_models__", None) or {}
    target = _target_clause(fname, cls.model_fields[fname], "", ref_models, model_names)
    return ":datatype" if target and target.startswith("sh/datatype ") else ":property"


def collect_relations(ordered: list, extra_relations: Iterable[tuple[str, str, str]] | None) -> dict[str, tuple[str, str]]:
    """`clj-rel-sym -> (kind_kw, doc)` del paquete: primero las de dominio, después los campos, en orden determinista."""
    relations: dict[str, tuple[str, str]] = {}
    for rel_name, rel_doc, rel_kind in extra_relations or ():
        _merge_relation(relations, sanitize_symbol(rel_name), normalize_relation_kind(rel_kind), str(rel_doc or rel_name).strip())
    model_names = {c.__name__ for c in ordered}
    for cls in ordered:
        obj_fields = _object_fields(cls)
        for fname in sorted(cls.model_fields.keys()):
            kind = _field_kind(cls, fname, obj_fields, model_names)
            _merge_relation(relations, sanitize_symbol(fname), kind, (cls.model_fields[fname].description or fname).strip())
    return relations
