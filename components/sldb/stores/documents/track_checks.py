"""What a file must pass to be tracked (`track_document_file`): it fits its model and reads back
identically; with `canonical`, the render it is rewritten to and the diff."""

from __future__ import annotations

import difflib
from pathlib import Path
from sldb.stores.documents.frontmatter_keys import refuse_undeclared_frontmatter
from sldb.stores.documents.refuse_structural_noise import refuse_structural_noise
from sldb.stores.policy import Policy
from sldb.core.exceptions import SLDBValidationError
from sldb.runtime.validation import (
    extract_model_data,
    render_model_markdown,
    validate_model_input_roundtrip,
)


def canonical_text(model_type: type, model_name: str, text: str, doc_path: Path) -> tuple[str, str]:
    """The canonical render of the payload extracted from `text`, and the unified diff against it.

    Extraction runs on the original hand-written text; an unextractable payload refuses here,
    before anything is written. Validation of the render happens in `refuse_unfit`, also before
    the caller rewrites the file.
    """
    try:
        payload = extract_model_data(model_type, text)
        rendered = render_model_markdown(model_type, payload)
    except Exception as exc:  # noqa: BLE001 - the CLI reports the extraction failure as the refusal
        raise SLDBValidationError(f"error: cannot extract {doc_path} as {model_name}: {exc}") from exc
    diff = "".join(difflib.unified_diff(text.splitlines(keepends=True), rendered.splitlines(keepends=True), fromfile=str(doc_path), tofile=f"{doc_path} (canonical)"))
    return rendered, diff


def refuse_unfit(model_type: type, text: str, doc_name: str, store_path: Path) -> None:
    """Refuse a text that does not round-trip, or carries noise or frontmatter the model does not declare."""
    _check_roundtrip(model_type, text, doc_name)
    refuse_structural_noise(model_type, text, doc_name, Policy.of_store(store_path))
    refuse_undeclared_frontmatter(model_type, text, doc_name)


def _check_roundtrip(model_type: type, text: str, doc_name: str = "") -> None:
    """Refuse a file that does not extract and re-render identically under the model (free for a
    text this process already proved, `roundtrip_attest`)."""
    from sldb.runtime.roundtrip_attest import proven

    if proven(model_type, text):
        return
    try:
        valid, details = validate_model_input_roundtrip(model_type, text)
    except Exception as exc:  # noqa: BLE001 - a model rejection (pydantic) leaves as the one validation error
        raise SLDBValidationError(f"{doc_name}: does not validate under {model_type.__name__}: {exc}") from exc
    if not valid:
        raise SLDBValidationError("Idempotency fail", details)
