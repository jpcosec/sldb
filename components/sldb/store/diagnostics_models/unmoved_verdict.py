"""The verdict of a document whose file has not moved since the SQLite index hashed it: clean,
without opening it (`stores check` reads only what moved, as `sldb.api.stores.stale_refresh`)."""

from __future__ import annotations

from pathlib import Path

from sldb.store.diagnostics_models.document_diagnosis import DocumentDiagnosis
from sldb.store.diagnostics_models.verdict_notes import note as verdict_note


def unmoved_diagnosis(doc, root: Path, state: tuple[int, int] | None, contract_ok: bool) -> DocumentDiagnosis | None:
    """The verdict of a document the index already vouches for, without opening it: its file
    has the lstat the index recorded when it hashed it, its hashes are complete (its text
    extracted then) and the contract stands. None when it has to be read and compared."""
    if state is None or state[1] < 0 or not contract_ok or not doc.source_hash or not doc.content_hash or not getattr(doc, "field_hashes", None):
        return None
    try:
        st = (root / doc.path).lstat()
    except OSError:
        return None
    if (st.st_mtime_ns, st.st_size) != state:
        return None
    return DocumentDiagnosis(name=doc.name, path=doc.path, content_ok=True, fields_ok=True, path_exists=True, note=verdict_note(True, True, contract_ok), content_on_disk=doc.source_hash, content_in_index=doc.source_hash, fields_on_disk=doc.content_hash, fields_in_index=doc.content_hash, changed_fields=[])


def indexed_file_states(store_path: Path) -> dict[tuple[str, str], tuple[int, int]]:
    """{(model, name): (mtime_ns, size)} each document's file had when the index hashed it."""
    from sldb.store.io import index_documents

    return {(m, n): (t, z) for m, n, _, _, t, z in index_documents.document_states(store_path)}
