"""CLI adapter over `sldb.api.save_document_payload`: prints progress and exits on a failed save."""
from typing import Any
from sldb.stores.documents.payload_save import save_document_payload
from sldb.core.exceptions import SLDBPayloadSaveError
from sldb.cli.output_format import emit

def save_payload(runtime_doc: Any, payload: dict[str, Any], store_arg: str | None, pythonpath: str | None,
                 fmt: str = "text", change: str = "") -> int:
    """Save a runtime document's new payload; an unregistered model/document or a broken
    round-trip exits with the error message, as the `fields` commands always have."""
    try:
        save_document_payload(store_arg, runtime_doc.model_name, runtime_doc.name, payload, pythonpath)
    except SLDBPayloadSaveError as exc:
        raise SystemExit(str(exc)) from exc
    mode, _, field = change.partition(":")
    payload_out = {"document": runtime_doc.name, "model": runtime_doc.model_name, "field": field, "action": mode, "saved": True}
    emit(payload_out, fmt, f"Updated field payload for '{runtime_doc.name}'")
    return 0
