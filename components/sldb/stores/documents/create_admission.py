"""What a new document must pass before it is written (`create_document`): it renders and reads
back identically, carries no noise its model does not declare, and the `on_write` rules admit it."""

from __future__ import annotations

from pathlib import Path
from typing import Any
from sldb.stores.documents.frontmatter_keys import refuse_undeclared_frontmatter
from sldb.stores.documents.on_write_gate import check_entering
from sldb.stores.documents.refuse_structural_noise import refuse_structural_noise
from sldb.stores.rules.rule_writes import refuse_unknown_family
from sldb.core.exceptions import SLDBValidationError
from sldb.runtime.validation import (
    render_model_markdown,
    validate_model_input_roundtrip,
)


def refuse_noise(model_type: type, markdown: str, name: str, store_path: Path | None = None) -> None:
    """Refuse a document whose headings (unless the store's policy allows them) or frontmatter
    keys the model never declares."""
    from sldb.stores.policy import Policy

    refuse_structural_noise(model_type, markdown, name, Policy.of_store(store_path) if store_path else None)
    refuse_undeclared_frontmatter(model_type, markdown, name)


def rendered_payload(location, model_type: type, payload: dict[str, Any], pythonpath: str | None) -> str:
    """The round-tripped Markdown, once a RuleDoc's subject names only registered models."""
    rendered = _render_roundtrip(model_type, payload, location.project_root)
    refuse_unknown_family(location.store_path, model_type, payload, pythonpath)
    return rendered


def _render_roundtrip(model_type: type, payload: dict[str, Any], ref_root: Path) -> str:
    """The payload rendered to Markdown, refused unless it extracts back identically.

    `ref_root` is the project root, so a composed field resolves its refs the way the project
    names them; without it they would resolve against whatever directory the caller runs in.
    """
    try:
        rendered = render_model_markdown(model_type, payload, ref_root)
        valid, details = validate_model_input_roundtrip(model_type, rendered)
    except Exception as exc:  # noqa: BLE001 - a model rejection (pydantic) leaves as the one validation error
        raise SLDBValidationError(f"payload does not validate under {model_type.__name__}: {exc}") from exc
    if not valid:
        raise SLDBValidationError("Idempotency fail", details)
    return rendered


def admit_new(sp: Path, registered, rendered: str, doc_name: str, payload: dict[str, Any], deferred_state: Any = None) -> list[dict[str, Any]]:
    """Refuse a document the model's structure or an `on_write` rule (H4) does not admit; return its alerts."""
    refuse_noise(registered.model_type, rendered, doc_name, sp)
    if deferred_state is not None:
        deferred_state.pending_writes.append((registered.model_type, f"{registered.entry.name}:{doc_name}", payload))
        deferred_state.pending_models[registered.entry.name] = (registered.entry, registered.model_type)
        return []
    return check_entering(sp, registered.model_type, registered.entry.name, doc_name, payload)
