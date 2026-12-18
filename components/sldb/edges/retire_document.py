"""`sldb.api.retire_document(store, document, reason, pythonpath=None)`: delete a document on
purpose, with a reason, only when nothing declares a reference to it.

A field of another document that names it (what `referrers` reports with origin `schema`) or
a RelationDoc whose `source_id` or `target_id` names it refuses the deletion with nothing written: rewrite or remove those references first
(`rewrite_references`, `sldb edges rewrite`). Mentions in prose do not block; they come back
in the report. The deletion is an `apply_batch` delete, so it is in the write journal with its
reason, can be undone with its `inverse`, and reaches `sldb.api.events` as
`sldb.document.delete` with `data.reason`.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.core.exceptions import SLDBDocumentTargetError, SLDBValidationError
from sldb.edges.referrers import referrers
from sldb.edges.retire_report import RetireReport
from sldb.edges.reference_target import resolve_target
from sldb.stores.documents.apply_batch import apply_batch
from sldb.stores.edge_reading import edges_from, edges_to
from sldb.stores.open_store import open_store


def retire_document(store: str | Path | None, document: str, reason: str, pythonpath: str | None = None) -> RetireReport:
    """Delete `document` with `reason`; see the module.

    Raises:
        SLDBValidationError: `reason` is blank.
        SLDBDocumentTargetError: `document` names no tracked document, or another document's
            field still names it (the message lists each one); nothing is written then.
    """
    if not str(reason or "").strip():
        raise SLDBValidationError("A retirement needs a reason.")
    location = open_store(store)
    target = _tracked_target(location, document)
    found = referrers(location.store_path, target.export_id, pythonpath)
    _refuse_referenced(location.store_path, target.export_id, found)
    model, name = target.export_id.split(":", 1)
    report = apply_batch(location.store_path, [{"id": name, "action": "delete", "model": model, "reason": reason.strip()}], pythonpath)
    mentions = sorted({r.location or r.source for r in found if r.origin != "schema"})
    return RetireReport(document=target.export_id, path=target.path, reason=reason.strip(), batch_id=report.batch_id, mentions=mentions)


def _tracked_target(location: Any, document: str) -> Any:
    """The tracked document `document` names; `SLDBDocumentTargetError` for anything else."""
    target = resolve_target(location, None, document)
    if target.path is None or target.export_id is None:
        raise SLDBDocumentTargetError(f"Not a tracked document: {document}")
    return target


def _refuse_referenced(store_path: Path, export_id: str, found: list[Any]) -> None:
    """Raise when a field of another document or a RelationDoc end still names the document."""
    declared = {f"{r.source} .{r.field}" for r in found if r.origin == "schema"} | _authored_edges(store_path, export_id)
    if declared:
        raise SLDBDocumentTargetError(f"{export_id} is still referenced by {', '.join(sorted(declared))}; rewrite or remove those references first")


def _authored_edges(store_path: Path, export_id: str) -> set[str]:
    """The RelationDocs whose `source_id` or `target_id` names the document (`referrers` reads fields, not edges)."""
    edges = edges_from(store_path, export_id, include_linked=False) + edges_to(store_path, export_id, include_linked=False)
    return {f"RelationDoc:{e.metadata['relation_doc']}" for e in edges if e.metadata.get("relation_doc")}
