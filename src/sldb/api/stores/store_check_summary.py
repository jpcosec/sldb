"""The per-document projection of a store diagnosis for `check_store`: verdict by category,
hash mismatches, and each model with its documents (the `models` of `stores check --format json`)."""

from __future__ import annotations

from typing import Any


def _classified(diagnosis: Any) -> dict[str, Any]:
    """The verdict split by category.

    `mismatched` lists every hash that moved, including the expected ones (text moved,
    fields held still). `damaged` is the documents changed or gone.
    """
    return {
        "damaged": [{"doc": d.name, "model": m, "note": d.note.value, "explain": d.explain()} for m, d in diagnosis.damaged_documents],
        "reformatted": [d.name for _m, d in diagnosis.reformatted_documents],
        "roster_only": [m.name for m in diagnosis.roster_only_models],
        "moved_contracts": [m.name for m in diagnosis.moved_contracts],
    }


def _summarize(diagnosis: Any) -> dict[str, Any]:
    checked = 0
    mismatched: list[dict[str, Any]] = []
    for model in diagnosis.models:
        for doc in model.documents:
            checked += 1
            _collect_mismatches(doc, mismatched)
    return {"checked": checked, "mismatched": mismatched}


# (reported kind, ok flag, value on disk now, value the index recorded)
_KINDS = (
    ("hash_c", "content_ok", "content_on_disk", "content_in_index"),
    ("hash_d", "fields_ok", "fields_on_disk", "fields_in_index"),
)


def _collect_mismatches(doc: Any, mismatched: list[dict[str, Any]]) -> None:
    for kind, ok, expected, actual in _KINDS:
        if not getattr(doc, ok):
            mismatched.append({"doc": doc.name, "expected": getattr(doc, expected), "actual": getattr(doc, actual), "kind": kind})


def model_payloads(diagnosis: Any) -> list[dict[str, Any]]:
    """Each model with its documents, as `stores check --format json` prints them under `models`."""
    return [_model_payload(model) for model in diagnosis.models]


def _model_payload(model: Any) -> dict[str, Any]:
    flags = {"hash_b_ok": model.roster_ok, "roster_ok": model.roster_ok, "contract_ok": model.contract_ok}
    state = {"legacy_contract": model.legacy_contract, "resolved": model.resolved, "roster_only_failure": model.roster_only_failure}
    return {"name": model.name, **flags, **state, "documents": [_doc_payload(d) for d in model.documents]}


def _doc_payload(doc: Any) -> dict[str, Any]:
    identity = {"name": doc.name, "path": doc.path, "path_exists": doc.path_exists}
    verdict = {"note": doc.note.value, "explain": doc.explain()}
    return {**identity, **_doc_hash_flags(doc), **verdict, **({"history": doc.history} if doc.history else {})}


def _doc_hash_flags(doc: Any) -> dict[str, Any]:
    """Both namings of the same two booleans: letters for existing readers, semantic names for new ones."""
    return {"hash_c_ok": doc.content_ok, "hash_d_ok": doc.fields_ok, "content_ok": doc.content_ok, "fields_ok": doc.fields_ok}
