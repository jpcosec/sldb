"""Las relaciones del paquete Kimun: las de dominio y las que salen de los campos de los modelos."""

from __future__ import annotations

from typing import Iterable

from sldb.models.kimun_clojure_text import sanitize_symbol
from sldb.models.structured_doc import StructuredNLDoc


def normalize_relation_kind(kind: str | None) -> str:
    """Normalize relation kind string to `:object` or `:property`."""
    cleaned = str(kind or ":property").strip().lower()
    if cleaned in ("object", ":object"):
        return ":object"
    return ":property"


def _promote_relation(relations: dict, sym: str, kind: str, doc: str) -> None:
    """Registra `(kind, doc)` para `sym` promoviendo `:object` sobre `:property` si ya había otra. """
    prev = relations.get(sym)
    if prev is None:
        relations[sym] = (kind, doc)
    elif prev[0] != kind and ":object" in (prev[0], kind):
        relations[sym] = (":object", prev[1])


def _object_fields(cls: type[StructuredNLDoc]) -> set[str]:
    """Los campos de `cls` que son referencia, contención o ancla de documento: relaciones `:object`."""
    refs = set(getattr(cls, "__references__", ()) or ())
    containment = set(getattr(cls, "__containment__", {}).keys())
    doc_anchors = set(getattr(cls, "__doc_anchors__", ()) or ())
    return refs | containment | doc_anchors


def collect_relations(ordered: list, extra_relations: Iterable[tuple[str, str, str]] | None) -> dict[str, tuple[str, str]]:
    """`clj-rel-sym -> (kind_kw, doc)` del paquete: primero las de dominio, después los campos, en orden determinista."""
    relations: dict[str, tuple[str, str]] = {}
    for rel_name, rel_doc, rel_kind in extra_relations or ():
        _promote_relation(relations, sanitize_symbol(rel_name), normalize_relation_kind(rel_kind), str(rel_doc or rel_name).strip())
    for cls in ordered:
        obj_fields = _object_fields(cls)
        for fname in sorted(cls.model_fields.keys()):
            finfo = cls.model_fields[fname]
            kind = ":object" if fname in obj_fields else ":property"
            _promote_relation(relations, sanitize_symbol(fname), kind, (finfo.description or fname).strip())
    return relations
