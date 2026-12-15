"""Atom references a spec or view declares, the ones that exist in the store, and their count.

A spec declares its atoms in the `atom_refs` of its `SpecNodeDoc` (and an entry in
`atoms:`/`atom_refs:` of its payload); a view, in those of the `SpecNodeDoc` it selects (or of
the specs it selects). Coverage is `{covered, total}`: how many of those references exist
among the store's documents. With no declared atoms it is `null`.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.api import load_runtime_documents

JsonDict = dict[str, Any]
SPEC_MODEL = "SpecDoc"
SPEC_NODE_MODEL = "SpecNodeDoc"


def store_documents(store_path: Path, pythonpath: str) -> list[Any]:
    """Los documentos del store, o `[]` si no se puede leer (el listado no se cae)."""
    try:
        return list(load_runtime_documents(Path(store_path), pythonpath, include_linked=False))
    except Exception:
        return []


def declared_atoms(payload: Any) -> set[str]:
    """Las referencias a atomos que un payload declara (`atoms:`/`atom_refs:`)."""
    if not isinstance(payload, dict):
        return set()
    refs = set()
    for key in ("atoms", "atom_refs"):
        for value in payload.get(key) or []:
            if isinstance(value, str) and value.strip():
                refs.add(value.strip())
    return refs


def existing_refs(documents: list[Any]) -> set[str]:
    """`Modelo:nombre`, el nombre y el `id:` de cada documento del store."""
    refs = set()
    for doc in documents:
        refs.add(f"{doc.model_name}:{doc.name}")
        refs.add(str(doc.name))
        doc_id = (doc.payload or {}).get("id")
        if isinstance(doc_id, str) and doc_id:
            refs.add(doc_id)
            refs.add(f"{doc.model_name}:{doc_id}")
    return refs


def coverage_of(declared: set[str], existing: set[str]) -> JsonDict | None:
    """`{covered, total}` de las referencias declaradas que existen; `None` si no hay ninguna."""
    if not declared:
        return None
    return {"covered": sum(1 for ref in declared if ref in existing), "total": len(declared)}
