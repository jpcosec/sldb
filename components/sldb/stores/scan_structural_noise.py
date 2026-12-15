"""Report the already-tracked documents whose headings their model never declares.

Diagnosis, not enforcement: `docs track` and `docs create` refuse new noise, while
this lists the documents that entered the store before the refusal existed. Every
document is reported, never skipped: a scan that quietly drops what it cannot read
is the same silent degradation the refusal exists to end.
"""

from __future__ import annotations

from pathlib import Path

from sldb.stores.documents.structural_noise import find_structural_noise
from sldb.stores.documents.structural_noise_report import StructuralNoiseReport
from sldb.store.source_read import guarded_text


def scan_structural_noise(store_path: Path, project_root: Path, pythonpath: str | None = None) -> list[StructuralNoiseReport]:
    """Every tracked document carrying headings its model does not declare.

    Args:
        store_path: The `.sldb` directory to scan.
        project_root: The root the documents' paths are relative to.
        pythonpath: Directory to import the model modules from.

    Returns:
        One report per noisy document, in store order; empty when the store is clean.
    """
    from sldb.stores.schema.model_registry.model_reference import resolve_model_ref
    from sldb.store.query import load_runtime_documents

    from sldb.stores.scan_cache import cached_per_document

    present = [(d, text) for d in load_runtime_documents(store_path, resolve_model_ref, pythonpath, accepted_only=True) if (text := guarded_text(project_root, project_root / d.path)) is not None]
    typed = cached_per_document(store_path, "structural-noise", [p for p in present if p[0].model_type is not None], _scan_one)
    found = [StructuralNoiseReport.model_validate(r) for _d, r in typed] + [StructuralNoiseReport.model_validate(_scan_one(d, t)) for d, t in present if d.model_type is None]
    order = {(d.model_name, d.name): i for i, (d, _t) in enumerate(present)}
    return sorted((r for r in found if not r.clean), key=lambda r: order.get((r.model, r.document), 0))


def _scan_one(doc, markdown: str) -> dict:
    """The noise report for one tracked document, as cacheable data."""
    return find_structural_noise(doc.model_type, markdown, doc.name).model_dump()
