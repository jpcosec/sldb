"""Layer 0 compiler: translates Pydantic `StructuredNLDoc` classes into deterministic
Kimun Ring 1 Clojure declarations + `pkg.edn`, cataloging unmappable constructs in `lost`.
"""

from __future__ import annotations

import hashlib
import os
import re
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any, Iterable, Literal, Union, get_args, get_origin

from pydantic import BaseModel

from sldb.models.structured_doc import StructuredNLDoc

_PY_MARKER_RE = re.compile(r"⸢py(?:,[^•⸥]*)?•([^⸥]+)⸥")


def _clj_str(value: str) -> str:
    """Format `value` as a safely escaped Clojure string literal."""
    escaped = (
        str(value)
        .replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", "\\n")
        .replace("\r", "\\r")
        .replace("\t", "\\t")
    )
    return f'"{escaped}"'


def _sanitize_sym(name: str) -> str:
    """Normalize arbitrary Python identifier `name` into a valid Clojure symbol."""
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", name.strip().replace("_", "-")).strip("-")
    if not cleaned or cleaned[0].isdigit():
        return f"f-{cleaned or 'unnamed'}"
    return cleaned


def _unwrap_optional(annotation: Any) -> tuple[Any, bool]:
    """Unwrap `Optional[T]` / `T | None` into `(inner, nullable?)`."""
    origin = get_origin(annotation)
    if origin is Union or str(origin) == "types.UnionType":
        args = [a for a in get_args(annotation) if a is not type(None)]
        nullable = len(args) < len(get_args(annotation))
        if len(args) == 1:
            return args[0], nullable
        return annotation, nullable
    return annotation, False


def _xsd_datatype(annotation: Any) -> str | None:
    """Map scalar/collection Pydantic field annotations to Kimun `xsd/*` datatypes."""
    inner, _ = _unwrap_optional(annotation)
    origin = get_origin(inner)
    if origin in (list, set, tuple):
        elem_args = get_args(inner)
        if elem_args:
            return _xsd_datatype(elem_args[0])
        return "xsd/string"
    if inner is bool:
        return "xsd/boolean"
    if inner is int:
        return "xsd/integer"
    if inner is float:
        return "xsd/double"
    if inner is str:
        return "xsd/string"
    if isinstance(inner, type) and issubclass(inner, Enum):
        return "xsd/string"
    return None


def _enum_choices(annotation: Any) -> list[str] | None:
    """Extract sorted string literals if `annotation` constrains closed `Literal` / `Enum` values."""
    inner, _ = _unwrap_optional(annotation)
    origin = get_origin(inner)
    if origin is Literal:
        vals = [str(a) for a in get_args(inner)]
        return sorted(dict.fromkeys(vals))
    if isinstance(inner, type) and issubclass(inner, Enum):
        return sorted(str(e.value) for e in inner)
    return None


def _class_hierarchy_sort(models: Iterable[type[StructuredNLDoc]]) -> list[type[StructuredNLDoc]]:
    """Topologically sort `models` (parents before subclasses, ties broken by `__name__`)."""
    model_set = {m for m in models if isinstance(m, type) and issubclass(m, StructuredNLDoc) and m is not StructuredNLDoc}
    ordered: list[type[StructuredNLDoc]] = []
    seen: set[type[StructuredNLDoc]] = set()

    def visit(cls: type[StructuredNLDoc]) -> None:
        if cls in seen:
            return
        for base in sorted(cls.__bases__, key=lambda b: b.__name__):
            if base in model_set:
                visit(base)
        seen.add(cls)
        ordered.append(cls)

    for m in sorted(model_set, key=lambda c: c.__name__):
        visit(m)
    return ordered


def _own_validators(model_cls: type[BaseModel]) -> list[str]:
    """Return validator names defined directly on `model_cls` (excluding base doc-anchor hook)."""
    dec = getattr(model_cls, "__pydantic_decorators__", None)
    if dec is None:
        return []
    names: list[str] = []
    for k, info in dec.field_validators.items():
        if info.func.__qualname__.startswith(f"{model_cls.__name__}."):
            names.append(str(k))
    for k, info in dec.model_validators.items():
        if info.func.__qualname__.startswith(f"{model_cls.__name__}.") and k != "_doc_anchor_forms":
            names.append(str(k))
    return sorted(dict.fromkeys(names))


@dataclass(frozen=True)
class CompiledPackage:
    """Deterministic Ring 1 Kimun package compiled from Pydantic `StructuredNLDoc` models."""

    pkg_id: str
    context: str
    entry: str
    clojure_text: str
    pkg_edn: str
    sha256: str
    lost: list[dict[str, str]]
    models: list[str]


def _default_prefix_for(pkg_id: str, ctx_parts: list[str], default_prefix: str | None) -> str:
    """Normalize explicit or package-derived `:default-prefix` to `^[a-z][a-z0-9-]*$`."""
    raw = default_prefix or (pkg_id.split("/", 1)[0] if "/" in pkg_id else (ctx_parts[0] if ctx_parts else "pkg"))
    cleaned = re.sub(r"[^a-z0-9-]+", "-", raw.strip().lower().replace("_", "-")).strip("-")
    if not cleaned or not cleaned[0].isalpha():
        return f"p-{cleaned}" if cleaned else "pkg"
    return cleaned


def _normalize_relation_kind(kind: str | None) -> str:
    """Normalize relation kind string to `:object` or `:property`."""
    cleaned = str(kind or ":property").strip().lower()
    if cleaned in ("object", ":object"):
        return ":object"
    return ":property"


def compile_models_to_package(
    models: Iterable[type[StructuredNLDoc]],
    *,
    pkg_id: str = "sldb/domain",
    context: str = "sldb.domain",
    version: str = "0.1.0",
    iri: str | None = None,
    default_prefix: str | None = None,
    extra_relations: Iterable[tuple[str, str, str]] | None = None,
) -> CompiledPackage:
    """Compile Pydantic `StructuredNLDoc` models into deterministic Ring 1 Clojure + `pkg.edn`.

    Emits classes (`rdfs/Class`, `rdfs/subClassOf`), typed field relations (`relation`),
    optional domain `extra_relations`, SHACL shapes (`sh/NodeShape`), semantic facet
    tokens, and template strings, while explicitly cataloging Python validators,
    `⸢py•...⸥` template code, and custom compositions in `lost`.
    """
    ordered = _class_hierarchy_sort(models)
    if not ordered:
        raise ValueError("compile_models_to_package requires at least one StructuredNLDoc subclass")

    pkg_iri = iri or f"urn:kimun:pkg:{pkg_id.replace('/', ':')}:"
    ctx_parts = [p for p in context.split(".") if p]
    entry_rel = "src/" + "/".join(ctx_parts) + ".clj"
    pfx = _default_prefix_for(pkg_id, ctx_parts, default_prefix)

    lost: list[dict[str, str]] = []
    relations: dict[str, tuple[str, str]] = {}  # clj-rel-sym -> (kind_kw, doc)

    # Collect domain extra_relations first, then model fields, promoting :object over :property.
    for rel_name, rel_doc, rel_kind in extra_relations or ():
        sym = _sanitize_sym(rel_name)
        kind = _normalize_relation_kind(rel_kind)
        doc = str(rel_doc or rel_name).strip()
        prev = relations.get(sym)
        if prev is None:
            relations[sym] = (kind, doc)
        elif prev[0] != kind and ":object" in (prev[0], kind):
            relations[sym] = (":object", prev[1])

    # Collect relations across all models in deterministic order before emitting forms.
    for cls in ordered:
        refs = set(getattr(cls, "__references__", ()) or ())
        containment = set(getattr(cls, "__containment__", {}).keys())
        doc_anchors = set(getattr(cls, "__doc_anchors__", ()) or ())
        obj_fields = refs | containment | doc_anchors

        for fname in sorted(cls.model_fields.keys()):
            finfo = cls.model_fields[fname]
            sym = _sanitize_sym(fname)
            kind = ":object" if fname in obj_fields else ":property"
            doc = (finfo.description or fname).strip()
            prev = relations.get(sym)
            if prev is None:
                relations[sym] = (kind, doc)
            elif prev[0] != kind:
                # Object kind wins when one subclass promotes a property to a reference.
                relations[sym] = (":object" if ":object" in (prev[0], kind) else prev[0], prev[1])

    lines: list[str] = [
        f"(ns {context}",
        f'  "Compiled Ring 1 declarations from Pydantic StructuredNLDoc models: {", ".join(c.__name__ for c in ordered)}."',
        f"  {{:iri {_clj_str(pkg_iri)} :vocab vocab.rdf :how :declared :by \"sldb-compiler\"}}",
        "  (:require [vocab.rdf :as rdf]",
        "            [vocab.rdfs :as rdfs]",
        "            [vocab.sh :as sh]))",
        "",
        ";; Domain relations derived from model fields",
        '(relation has-template "Original StructuredNLDoc __template__ string attached to class A." {:kind :property})',
        '(relation semantic-facet "Compiled semantic facet token attached to class A." {:kind :property})',
    ]

    for sym in sorted(relations.keys()):
        kind, doc = relations[sym]
        lines.append(f"(relation {sym} {_clj_str(doc)} {{:kind {kind}}})")

    lines.append("")
    lines.append(";; Class hierarchy")
    model_names = {c.__name__ for c in ordered}
    for cls in ordered:
        cname = cls.__name__
        csym = f"{context}/{cname}"
        lines.append(f"(rdf/type {csym} rdfs/Class)")
        for base in sorted(cls.__bases__, key=lambda b: b.__name__):
            if base.__name__ in model_names:
                lines.append(f"(rdfs/subClassOf {csym} {context}/{base.__name__})")

        tpl = str(getattr(cls, "__template__", "") or "")
        if tpl:
            lines.append(f"(has-template {csym} {_clj_str(tpl)})")
            for py_expr in sorted(set(_PY_MARKER_RE.findall(tpl))):
                lost.append(
                    {
                        "what": "template-python-marker",
                        "model": cname,
                        "name": py_expr.strip(),
                        "reason": "embedded ⸢py•...⸥ code cannot execute in neutral Ring 1",
                    }
                )

        semantics = getattr(cls, "__semantics__", None) or {}
        for axis in sorted(semantics.keys()):
            vals = semantics[axis]
            items = vals if isinstance(vals, (list, tuple, set)) else [vals]
            for v in sorted(str(x) for x in items):
                lines.append(f"(semantic-facet {csym} {_clj_str(f'{axis}:{v}')})")

        for vname in _own_validators(cls):
            lost.append(
                {
                    "what": "pydantic-validator",
                    "model": cname,
                    "name": vname,
                    "reason": "imperative Python field/model validator does not lower to SHACL",
                }
            )

        for comp_name in sorted((getattr(cls, "__compositions__", None) or {}).keys()):
            lost.append(
                {
                    "what": "composition-resolver",
                    "model": cname,
                    "name": str(comp_name),
                    "reason": "runtime Python document composition hook stays at the Python boundary",
                }
            )

    lines.append("")
    lines.append(";; SHACL shapes")
    for cls in ordered:
        cname = cls.__name__
        csym = f"{context}/{cname}"
        shape_sym = f"{context}/{cname}Shape"
        ref_models = getattr(cls, "__reference_models__", None) or {}
        props_lines: list[str] = []
        for fname in sorted(cls.model_fields.keys()):
            finfo = cls.model_fields[fname]
            sym = _sanitize_sym(fname)
            psym = f"{context}/{sym}"
            clauses = [f"sh/path {psym}"]
            _, nullable = _unwrap_optional(finfo.annotation)
            if finfo.is_required() and not nullable:
                clauses.append("sh/minCount 1")
            origin = get_origin(finfo.annotation)
            is_list = origin in (list, set, tuple)
            if not is_list:
                clauses.append("sh/maxCount 1")
            target_models = ref_models.get(fname) or []
            if len(target_models) == 1 and target_models[0] in model_names:
                clauses.append(f"sh/class {context}/{target_models[0]}")
            else:
                dt = _xsd_datatype(finfo.annotation)
                if dt:
                    clauses.append(f"sh/datatype {dt}")
            choices = _enum_choices(finfo.annotation)
            if choices:
                clauses.append("sh/in [" + " ".join(_clj_str(c) for c in choices) + "]")
            props_lines.append("{" + " ".join(clauses) + "}")

        lines.append(f"(sh/NodeShape {shape_sym}")
        lines.append(f"  {{sh/targetClass {csym}")
        if props_lines:
            lines.append("   sh/property [" + "\n                ".join(props_lines) + "]})")
        else:
            lines.append("   sh/property []})")

    clojure_text = "\n".join(lines) + "\n"
    sha = hashlib.sha256(clojure_text.encode("utf-8")).hexdigest()
    shapes_list = " ".join(f"{context}/{c.__name__}Shape" for c in ordered)
    pkg_edn = (
        f"{{:id {pkg_id}, "
        f":ring 1, "
        f":version {_clj_str(version)}, "
        f":iri {_clj_str(pkg_iri)}, "
        f":entry {_clj_str(entry_rel)}, "
        f":default-prefix {_clj_str(pfx)}, "
        f':requires #:vocab{{rdf "1.0.0", rdfs "1.0.0", sh "1.0.0"}}, '
        f":provides {{:ontologies [{context}], :shapes [{shapes_list}]}}, "
        f":sha256 {_clj_str(sha)}}}\n"
    )
    return CompiledPackage(
        pkg_id=pkg_id,
        context=context,
        entry=entry_rel,
        clojure_text=clojure_text,
        pkg_edn=pkg_edn,
        sha256=sha,
        lost=lost,
        models=[c.__name__ for c in ordered],
    )


def compile_model_to_kimun(
    model_cls: type[StructuredNLDoc],
    *,
    pkg_id: str | None = None,
    context: str | None = None,
) -> CompiledPackage:
    """Compile a single `StructuredNLDoc` model class (including in-list parents) to Ring 1."""
    slug = _sanitize_sym(model_cls.__name__).lower()
    return compile_models_to_package(
        [model_cls],
        pkg_id=pkg_id or f"sldb/{slug}",
        context=context or f"sldb.{slug}",
    )


def write_compiled_package(pkg: CompiledPackage, pkg_dir: str | os.PathLike[str]) -> Path:
    """Write `pkg.edn` and entry `.clj` into `pkg_dir` cleanly."""
    root = Path(pkg_dir)
    entry_path = root / pkg.entry
    entry_path.parent.mkdir(parents=True, exist_ok=True)
    entry_path.write_text(pkg.clojure_text, encoding="utf-8")
    (root / "pkg.edn").write_text(pkg.pkg_edn, encoding="utf-8")
    return root
