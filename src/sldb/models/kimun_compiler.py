"""Layer 0 compiler: translates Pydantic `StructuredNLDoc` classes into deterministic
Kimun Ring 1 Clojure declarations + `pkg.edn`, cataloging unmappable constructs in `lost`.
"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
from typing import Iterable

from sldb.models.kimun_class_forms import class_forms
from sldb.models.kimun_compiled_package import CompiledPackage
from sldb.models.kimun_package_assembly import class_hierarchy_sort, compiled_package, package_header, package_target
from sldb.models.kimun_clojure_text import clojure_string, sanitize_symbol
from sldb.models.kimun_relations import collect_relations
from sldb.models.kimun_shapes import shape_forms
from sldb.models.structured_doc import StructuredNLDoc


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
    ordered = class_hierarchy_sort(models)
    if not ordered:
        raise ValueError("compile_models_to_package requires at least one StructuredNLDoc subclass")
    pkg_iri, ctx_parts, entry_rel, pfx = package_target(pkg_id, context, iri, default_prefix)
    lost: list[dict[str, str]] = []
    lines = _compiled_lines(ordered, context, pkg_iri, extra_relations, lost)
    clojure_text = "\n".join(lines) + "\n"
    sha = hashlib.sha256(clojure_text.encode("utf-8")).hexdigest()
    return compiled_package(pkg_id, version, context, entry_rel, pkg_iri, pfx, ordered, clojure_text, sha, lost)


def _compiled_lines(ordered: list, context: str, pkg_iri: str, extra_relations, lost: list) -> list[str]:
    """Las líneas del texto Clojure: encabezado, relaciones, clases con lo perdido, y shapes SHACL."""
    lines = package_header(context, pkg_iri, ordered)
    lines += [f"(relation {sym} {clojure_string(doc)} {{:kind {kind}}})" for sym, (kind, doc) in sorted(collect_relations(ordered, extra_relations).items())]
    lines += ["", ";; Class hierarchy", *class_forms(ordered, context, lost), "", ";; SHACL shapes", *shape_forms(ordered, context)]
    return lines


def compile_model_to_kimun(
    model_cls: type[StructuredNLDoc],
    *,
    pkg_id: str | None = None,
    context: str | None = None,
) -> CompiledPackage:
    """Compile a single `StructuredNLDoc` model class (including in-list parents) to Ring 1."""
    slug = sanitize_symbol(model_cls.__name__).lower()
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
