"""Materialize static Python facts into authored, tracked documentation."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from sldb.models.knowledge_surface import PythonSymbolDoc
from sldb.runtime.roundtrip_attest import attest
from sldb.runtime.validation import extract_model_data, render_model_markdown
from sldb.store.source_guard import refuse_unread
from sldb.store.source_read import read_source_text
from .python_purpose import merged_purpose

from .planned_document import PlannedDocument
from .python_doc_ids import document_ids
from .python_symbol import PythonSymbol


def plan_python_documents(records: list[PythonSymbol], system: str, output: Path, architecture_spec: Path | None = None) -> list[PlannedDocument]:
    _validate_system(system)
    spec = _architecture_spec(architecture_spec, output.parent)
    plans = [_plan(record, (system, doc_id), output, spec) for record, doc_id in zip(records, document_ids(records, system))]
    plans += _lost_plans(plans, system, output)
    _validate_paths(plans, output)
    return plans


def _lost_plans(plans: list[PlannedDocument], system: str, output: Path) -> list[PlannedDocument]:
    """Plans marking retained documents whose symbol left the scanned source as lost (never deleted/untracked)."""
    expected = {plan.path for plan in plans}
    lost = []
    for raw in sorted((output / "symbols").glob(f"python-{system}-*.md")):
        if plan := _lost_plan(raw, output, expected):
            lost.append(plan)
    return lost


def _lost_plan(raw, output: Path, expected: set[Path]) -> PlannedDocument | None:
    """El plan `lost` de un documento retenido cuya ruta ya no espera ningún símbolo, o None si sigue esperado."""
    refuse_unread(output, raw, f"PythonSymbolDoc:{raw.stem}")
    path = raw.resolve()
    if path in expected:
        return None
    previous = read_source_text(path)
    existing = extract_model_data(PythonSymbolDoc, previous)
    payload = PythonSymbolDoc.model_validate({**existing, "lost": True})
    return _planned(path, previous, existing, {"lost": True}, payload)


def _validate_system(system: str) -> None:
    if not re.fullmatch(r"[a-z][a-z0-9_-]*", system):
        raise ValueError("system must be a lowercase identifier without path separators")


def _plan(record: PythonSymbol, named: tuple[str, str], output: Path, spec: str) -> PlannedDocument:
    fields = _fields(record, named, spec)
    refuse_unread(output, raw := output / "symbols" / f"{fields['id']}.md", f"PythonSymbolDoc:{fields['id']}")  # knowledge/ is generated: a symlink there is refused
    path = raw.resolve()
    previous = read_source_text(path) if path.exists() else None
    existing = extract_model_data(PythonSymbolDoc, previous) if previous else _defaults(record)
    fields["purpose"] = merged_purpose(existing.get("purpose"), existing.get("docstring"), record.docstring)
    payload = PythonSymbolDoc.model_validate({**existing, **fields})
    return _planned(path, previous, existing, fields, payload)


def _fields(record: PythonSymbol, named: tuple[str, str], spec: str) -> dict:
    system, doc_id = named
    digest = hashlib.sha256(json.dumps(record.model_dump(), sort_keys=True).encode()).hexdigest()
    return {"id": doc_id, "system": system, "module": record.module,
            "qualname": record.qualname, "kind": record.kind, "source_path": record.path,
            "source_span": f"{record.line_start}:{record.line_end}", "source_sha256": record.source_sha256, "lost": False,
            "signature": record.signature or "Not applicable.", "docstring": (record.docstring or "").rstrip() or "Not documented.",
            "imports": json.dumps(record.imports), "architecture_spec": spec,
            "provenance": f"python-ast:{record.id}; contract-sha256:{digest}"}


def _architecture_spec(path: Path | None, root: Path) -> str:
    if path is None:
        return "Not declared."
    resolved = path.resolve()
    if not resolved.is_relative_to(root.resolve()) or not resolved.is_file():
        raise ValueError("Architecture spec must be an existing file within the project")
    return f"{resolved.relative_to(root)}; sha256={hashlib.sha256(resolved.read_bytes()).hexdigest()}"


def _defaults(record: PythonSymbol) -> dict:
    return {"purpose": "Not documented.", "architecture": "Not documented.", "tags": []}


def _planned(path, previous, existing, fields, payload) -> PlannedDocument:
    markdown = render_model_markdown(PythonSymbolDoc, payload.model_dump(mode="json")) + "\n"
    if extract_model_data(PythonSymbolDoc, markdown) != payload.model_dump(mode="json"):
        raise ValueError(f"Documentation roundtrip failed: {path}")
    attest(PythonSymbolDoc, markdown)
    return PlannedDocument(path=path, payload=payload, markdown=markdown, previous=previous,
                           changed=previous is None or any(existing.get(key) != value for key, value in fields.items()))


def _validate_paths(plans: list[PlannedDocument], output: Path) -> None:
    if len({plan.path for plan in plans}) != len(plans):
        raise ValueError("Python symbols collide when converted to document IDs")
    if any(not plan.path.is_relative_to(output.resolve()) for plan in plans):
        raise ValueError("A documentation destination escapes the output directory")
