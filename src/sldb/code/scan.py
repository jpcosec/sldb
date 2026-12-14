"""Scan source files into symbol facts; `.ts`, `.tsx`, `.js` and `.jsx` go to `lang_ts`, `.sql` to `lang_sql`. A Python file gives its
module, classes, functions and methods (qualified name, span, docstring, signature, fingerprints; from kimun's adapter), with their
bases, decorators and calls (`py_calls`), then its module- and class-level `assignment` and `call` facts (`py_statements`), whose ids
come in a second pass over the whole scan (`Ids.flush`). A definition under `if`, `try` or any statement other than a class or
function body is not a symbol (its owner chain is not a chain of definitions), exactly like `ast`-based scanners.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

from sldb.code.facts import fact, key_of, rels
from sldb.code.files import find_files
from sldb.code.fingerprints import fingerprints
from sldb.code.ids import Ids
from sldb.code.imports import py_module_name
from sldb.code.lang_sql import scan_sql_file
from sldb.code.readers import field_text, py_doc, py_end_line, py_native_kind, py_signature
from sldb.code.runtime import TS_SUFFIXES, parse
from sldb.code.lang_ts import scan_ts_file
from sldb.code.py_calls import definition_extras
from sldb.code.py_module import module_fact
from sldb.code.py_definitions import analyze_definitions
from sldb.code.py_statement_bindings import import_aliases, settings_literals
from sldb.code.py_statements import class_owners, statement_facts
from sldb.code.tree_settings import tree_settings



def scan_tree(root: Path) -> list[dict[str, Any]]:
    """Every source file under `root` (see `find_files`), facts sorted by id; one id space for the whole tree."""
    idgen, facts = Ids(), []
    for rel in find_files(root):
        facts.extend(scan_file(rel, root, idgen))
    return sorted(idgen.flush(facts), key=lambda f: f["id"])


def scan_file(rel: str, root: Path, idgen: Ids | None = None, src: bytes | None = None) -> list[dict[str, Any]]:
    """The facts of one file: the module, its definitions in source order, then its statements. With the caller's `idgen` the
    statements' ids wait for its `flush` (`scan_tree`, `code_facts`); without one, they are given before returning. `src` is
    the file's bytes already read by the caller: when given, nothing is read from `root`."""
    if idgen is None:
        return (ids := Ids()).flush(scan_file(rel, root, ids, src))
    if rel.endswith(TS_SUFFIXES + (".sql",)):
        return (scan_sql_file if rel.endswith(".sql") else scan_ts_file)(rel, root, idgen, src)
    return _scan_python(rel, root, idgen, src)


def _scan_python(rel: str, root: Path, idgen: Ids, src: bytes | None = None) -> list[dict[str, Any]]:
    from_root = src is None
    src = (root / rel).read_bytes() if from_root else src
    rootn, module = parse(src).root_node, py_module_name(rel)
    digest = "sha256:" + hashlib.sha256(src).hexdigest()
    mid = idgen.take(module or "__init__")
    items, owners, names, captured = analyze_definitions(rootn, src)
    defs, ids = _definition_facts(items, owners, names, captured, src, module, mid, rel, digest, idgen)
    classes, class_names = _class_targets(items, names, ids)
    ctx = _statement_context(src, rootn, module, rel, root, from_root, digest, classes, class_names)
    return [module_fact(mid, module, rel, rootn, src, digest)] + defs + statement_facts([(rootn, mid, "")] + class_owners(items, names, ids), ctx, idgen)


def _statement_context(src, rootn, module, rel, root, from_root, digest, classes, class_names) -> dict[str, Any]:
    """El contexto de los statements de un módulo: fuente, settings del árbol si los nombra, clases e imports.

    Los `settings.py` del árbol se leen solo cuando este archivo nombra `settings.<NAME>`:
    un archivo que nunca lo hace (casi todos) no paga el recorrido del árbol."""
    needs_tree = from_root and b"settings." in src
    settings = {**(tree_settings(root) if needs_tree else {}), **settings_literals(rootn, src)}
    return {"src": src, "module": module, "rel": rel, "digest": digest, "settings": settings,
            "classes": classes, "class_names": class_names, "imports": import_aliases(rootn, src, module)}


def _class_targets(items: list, names: dict, ids: dict) -> tuple[dict[str, str], dict[str, str | None]]:
    """The classes extracted from this file: qualified name -> fact id, and bare name -> fact id (None when two
    extracted classes share the bare name, so a bare reference to it cannot be told apart)."""
    classes: dict[str, str] = {}
    class_names: dict[str, str | None] = {}
    for cap, n in items:
        k = key_of(n)
        if cap != "class" or k not in ids or names.get(k) is None:
            continue
        classes[names[k]] = ids[k]
        tail = names[k].rsplit(".", 1)[-1]
        class_names[tail] = ids[k] if tail not in class_names or class_names[tail] == ids[k] else None
    return classes, class_names


def _definition_facts(items, owners, names, captured, src, module, mid, rel, digest, idgen) -> tuple[list[dict[str, Any]], dict]:
    ids, facts = {}, []
    for cap, n in items:
        k, q = key_of(n), names.get(key_of(n))
        if q is None:
            continue
        kind = "method" if cap == "function" and owners[k] != "root" and captured[owners[k]][0] == "class" else cap
        ids[k] = idgen.take(f"{module}.{q}" if module else q)
        facts.append(_definition_fact(n, ids[k], kind, q, mid if owners[k] == "root" else ids.get(owners[k]), src, module, rel, digest))
    return facts, ids


def _definition_fact(n, fid, kind, q, owner_id, src, module, rel, digest) -> dict[str, Any]:
    extra_rels, extra_attrs = definition_extras(n, src)
    return fact(id=fid, kind=kind, name=field_text(n, src, "name"), qualified_name=q, path=rel, span={"start_line": n.start_point[0] + 1, "end_line": py_end_line(n)},
                source_hash=digest, signature=py_signature(n, src), doc=py_doc(n, src), relations=sorted(rels(owner_id) + extra_rels, key=lambda r: (r["type"], r["target"])),
                attrs={"native_kind": py_native_kind(n, src), "module": module, **extra_attrs}, fingerprints=fingerprints(n, src))
