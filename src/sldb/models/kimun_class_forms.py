"""Las formas de clase del paquete Kimun y lo que no baja a Ring 1, catalogado en `lost`."""

from __future__ import annotations

import re
from pydantic import BaseModel

from sldb.models.kimun_clojure_text import clojure_string
from sldb.models.structured_doc import StructuredNLDoc

_PY_MARKER_RE = re.compile(r"⸢py(?:,[^•⸥]*)?•([^⸥]+)⸥")


def _validator_keys(mapping: dict, cls_name: str, skip: frozenset[str]) -> list[str]:
    """Los nombres de una tabla de validadores definidos directamente en `cls_name`."""
    prefix = f"{cls_name}."
    return [str(k) for k, info in mapping.items() if info.func.__qualname__.startswith(prefix) and k not in skip]


def own_validators(model_cls: type[BaseModel]) -> list[str]:
    """Return validator names defined directly on `model_cls` (excluding base doc-anchor hook)."""
    dec = getattr(model_cls, "__pydantic_decorators__", None)
    if dec is None:
        return []
    names = _validator_keys(dec.field_validators, model_cls.__name__, frozenset())
    names += _validator_keys(dec.model_validators, model_cls.__name__, frozenset({"_doc_anchor_forms"}))
    return sorted(dict.fromkeys(names))


def _template_forms(cls: type[StructuredNLDoc], csym: str, lost: list) -> list[str]:
    """La forma `has-template` de `cls` y los marcadores `⸢py•...⸥` de su plantilla, catalogados como perdidos."""
    tpl = str(getattr(cls, "__template__", "") or "")
    if not tpl:
        return []
    for py_expr in sorted(set(_PY_MARKER_RE.findall(tpl))):
        lost.append({"what": "template-python-marker", "model": cls.__name__, "name": py_expr.strip(),
                     "reason": "embedded ⸢py•...⸥ code cannot execute in neutral Ring 1"})
    return [f"(has-template {csym} {clojure_string(tpl)})"]


def _semantic_forms(cls: type[StructuredNLDoc], csym: str) -> list[str]:
    """Las formas `semantic-facet` de los ejes semánticos declarados de `cls`, en orden."""
    forms = []
    semantics = getattr(cls, "__semantics__", None) or {}
    for axis in sorted(semantics.keys()):
        vals = semantics[axis]
        items = vals if isinstance(vals, (list, tuple, set)) else [vals]
        forms.extend(f"(semantic-facet {csym} {clojure_string(f'{axis}:{v}')})" for v in sorted(str(x) for x in items))
    return forms


def _catalog_unsupported(cls: type[StructuredNLDoc], lost: list) -> None:
    """Lo imperativo de `cls` que no baja a SHACL —validadores y composiciones— queda en `lost`."""
    for vname in own_validators(cls):
        lost.append({"what": "pydantic-validator", "model": cls.__name__, "name": vname,
                     "reason": "imperative Python field/model validator does not lower to SHACL"})
    for comp_name in sorted((getattr(cls, "__compositions__", None) or {}).keys()):
        lost.append({"what": "composition-resolver", "model": cls.__name__, "name": str(comp_name),
                     "reason": "runtime Python document composition hook stays at the Python boundary"})


def _class_form(cls: type[StructuredNLDoc], context: str, model_names: set[str], lost: list) -> list[str]:
    """La forma de una clase: tipo, herencia declarada, plantilla, facetas semánticas y lo perdido."""
    csym = f"{context}/{cls.__name__}"
    forms = [f"(rdf/type {csym} rdfs/Class)"]
    forms += [f"(rdfs/subClassOf {csym} {context}/{base.__name__})" for base in sorted(cls.__bases__, key=lambda b: b.__name__)
              if base.__name__ in model_names]
    forms += _template_forms(cls, csym, lost)
    forms += _semantic_forms(cls, csym)
    _catalog_unsupported(cls, lost)
    return forms


def class_forms(ordered: list, context: str, lost: list) -> list[str]:
    """Las formas de clase de todos los modelos, en el orden de la jerarquía ya ordenada."""
    model_names = {c.__name__ for c in ordered}
    forms: list[str] = []
    for cls in ordered:
        forms.extend(_class_form(cls, context, model_names, lost))
    return forms
