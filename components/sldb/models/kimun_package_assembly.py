"""El ensamblado del paquete Kimun: orden de la jerarquía, identidad del paquete y su `pkg.edn`."""

from __future__ import annotations

import re
from typing import Iterable

from sldb.models.kimun_clojure_text import clojure_string
from sldb.models.kimun_compiled_package import CompiledPackage
from sldb.models.structured_doc import StructuredNLDoc


def place_after_bases(cls: type[StructuredNLDoc], model_set: set, seen: set, ordered: list) -> None:
    """Coloca `cls` en `ordered` después de las bases suyas que también se compilan."""
    if cls in seen:
        return
    for base in sorted(cls.__bases__, key=lambda b: b.__name__):
        if base in model_set:
            place_after_bases(base, model_set, seen, ordered)
    seen.add(cls)
    ordered.append(cls)


def class_hierarchy_sort(models: Iterable[type[StructuredNLDoc]]) -> list[type[StructuredNLDoc]]:
    """Topologically sort `models` (parents before subclasses, ties broken by `__name__`)."""
    model_set = {m for m in models if isinstance(m, type) and issubclass(m, StructuredNLDoc) and m is not StructuredNLDoc}
    ordered: list[type[StructuredNLDoc]] = []
    seen: set[type[StructuredNLDoc]] = set()
    for m in sorted(model_set, key=lambda c: c.__name__):
        place_after_bases(m, model_set, seen, ordered)
    return ordered
def default_prefix_for(pkg_id: str, ctx_parts: list[str], default_prefix: str | None) -> str:
    """Normalize explicit or package-derived `:default-prefix` to `^[a-z][a-z0-9-]*$`."""
    raw = default_prefix or (pkg_id.split("/", 1)[0] if "/" in pkg_id else (ctx_parts[0] if ctx_parts else "pkg"))
    cleaned = re.sub(r"[^a-z0-9-]+", "-", raw.strip().lower().replace("_", "-")).strip("-")
    if not cleaned or not cleaned[0].isalpha():
        return f"p-{cleaned}" if cleaned else "pkg"
    return cleaned
def pkg_edn_head(pkg_id: str, version: str, pkg_iri: str, entry_rel: str, pfx: str) -> list[str]:
    """La primera mitad del `pkg.edn`: id, ring, versión, IRI, entry y default-prefix."""
    return [
        f"{{:id {pkg_id}, ",
        ":ring 1, ",
        f":version {clojure_string(version)}, ",
        f":iri {clojure_string(pkg_iri)}, ",
        f":entry {clojure_string(entry_rel)}, ",
        f":default-prefix {clojure_string(pfx)}, ",
    ]


def pkg_edn_tail(context: str, ordered: list, sha: str) -> list[str]:
    """La segunda mitad del `pkg.edn`: requires, provides y el sha256 del texto compilado."""
    shapes_list = " ".join(f"{context}/{c.__name__}Shape" for c in ordered)
    return [
        ':requires #:vocab{rdf "1.0.0", rdfs "1.0.0", sh "1.0.0"}, ',
        f":provides {{:ontologies [{context}], :shapes [{shapes_list}]}}, ",
        f":sha256 {clojure_string(sha)}}}\n",
    ]


def pkg_edn_text(pkg_id: str, version: str, pkg_iri: str, entry_rel: str, pfx: str, context: str, ordered: list, sha: str) -> str:
    """El texto de `pkg.edn` del paquete compilado."""
    head = pkg_edn_head(pkg_id, version, pkg_iri, entry_rel, pfx)
    return "".join([*head, *pkg_edn_tail(context, ordered, sha)])
def package_target(pkg_id: str, context: str, iri: str | None, default_prefix: str | None) -> tuple[str, list[str], str, str]:
    """La identidad del paquete: su IRI, las partes del contexto, la entrada `.clj` y el default-prefix."""
    pkg_iri = iri or f"urn:kimun:pkg:{pkg_id.replace('/', ':')}:"
    ctx_parts = [p for p in context.split(".") if p]
    entry_rel = "src/" + "/".join(ctx_parts) + ".clj"
    return pkg_iri, ctx_parts, entry_rel, default_prefix_for(pkg_id, ctx_parts, default_prefix)
def compiled_package(pkg_id, version, context, entry_rel, pkg_iri, pfx, ordered, clojure_text, sha, lost) -> CompiledPackage:
    """El `CompiledPackage` final: texto, su `pkg.edn` con el sha, lo perdido y los modelos."""
    return CompiledPackage(pkg_id=pkg_id, context=context, entry=entry_rel, clojure_text=clojure_text,
                           pkg_edn=pkg_edn_text(pkg_id, version, pkg_iri, entry_rel, pfx, context, ordered, sha),
                           sha256=sha, lost=lost, models=[c.__name__ for c in ordered])


def ns_header(context: str, pkg_iri: str, ordered: list) -> list[str]:
    """Las líneas `(ns ...)` del paquete: contexto, descripción compilada, IRI y requires."""
    return [
        f"(ns {context}",
        f'  "Compiled Ring 1 declarations from Pydantic StructuredNLDoc models: {", ".join(c.__name__ for c in ordered)}."',
        f"  {{:iri {clojure_string(pkg_iri)} :vocab vocab.rdf :how :declared :by \"sldb-compiler\"}}",
        "  (:require [vocab.rdf :as rdf]",
        "            [vocab.rdfs :as rdfs]",
        "            [vocab.sh :as sh]))",
    ]


def package_header(context: str, pkg_iri: str, ordered: list) -> list[str]:
    """El encabezado `(ns ...)` del paquete y las dos relaciones de dominio fijas."""
    fixed = ['(relation has-template "Original StructuredNLDoc __template__ string attached to class A." {:kind :property})',
             '(relation semantic-facet "Compiled semantic facet token attached to class A." {:kind :property})']
    return [*ns_header(context, pkg_iri, ordered), "", ";; Domain relations derived from model fields", *fixed]
