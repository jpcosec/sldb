"""Atom coverage of the specs in the store, for the `/notations*` routes."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.cli.serve.atom_coverage import SPEC_MODEL, SPEC_NODE_MODEL, JsonDict, coverage_of, declared_atoms, existing_refs, store_documents


def spec_atom_refs(spec_doc: Any, documents: list[Any]) -> set[str]:
    """Los atomos de una spec: los de sus `SpecNodeDoc` (por `nodes` o por su campo `spec`)."""
    payload = spec_doc.payload or {}
    refs = declared_atoms(payload)
    listed = {value.strip() for value in payload.get("nodes") or [] if isinstance(value, str)}
    for doc in documents:
        if doc.model_name != SPEC_NODE_MODEL:
            continue
        node_payload = doc.payload or {}
        if f"{SPEC_NODE_MODEL}:{doc.name}" in listed or str(node_payload.get("spec") or "") == f"{SPEC_MODEL}:{spec_doc.name}":
            refs |= declared_atoms(node_payload)
    return refs


def specs_with_coverage(store_path: Path, pythonpath: str) -> list[JsonDict]:
    """`[{ref, coverage}]` de las specs del store, por nombre."""
    documents = store_documents(store_path, pythonpath)
    existing = existing_refs(documents)
    return [
        {"ref": f"{SPEC_MODEL}:{doc.name}", "coverage": coverage_of(spec_atom_refs(doc, documents), existing)}
        for doc in sorted((d for d in documents if d.model_name == SPEC_MODEL), key=lambda d: d.name)
    ]
