"""H4: a document that enters the store (`create_document`, `track_document_file`) passes the
`on_write` rules as a save would (rules.md §9.1): an `error` refuses it before anything is
written or tracked. There is no earlier index to read, so the subject is the document with its
model, its tags and the new payload, and no previous edges."""

from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from sldb.stores.rules.rules_on_write import check_on_write
from sldb.core.exceptions import SLDBRuleViolationError, SLDBValidationError
from sldb.runtime.validation import extract_model_data

_DEFERRED: list[list[Any]] = []
_QUEUED: list[list[tuple[type, str, dict[str, Any]]]] = []


@contextmanager
def deferring_errors() -> Iterator[list[Any]]:
    """Inside the block an `error` finding does not refuse the document: it is tracked and the
    finding collected in the list yielded. `stores build` indexes sources that already exist,
    so a rule they break is reported once the index is whole, never left half built."""
    found: list[Any] = []
    _DEFERRED.append(found)
    try:
        yield found
    finally:
        _DEFERRED.pop()


@contextmanager
def deferring_rules() -> Iterator[list[tuple[type, str, dict[str, Any]]]]:
    """Inside the block an entering or saved document does not run the `on_write` rules now:
    its `(model_type, node, payload)` is queued (see `queue_rule_check`) for the caller to
    evaluate once over the whole batch. One check per document loads the rule graph and
    re-scans the index (linked stores included), which on a large store costs ~0.6 s per
    document; a batch of thousands paid that per document. The caller runs
    `check_on_write_batch` over the yielded queue when the batch is written."""
    queued: list[tuple[type, str, dict[str, Any]]] = []
    _QUEUED.append(queued)
    try:
        yield queued
    finally:
        _QUEUED.pop()


def queue_rule_check(model_type: type, node: str, payload: dict[str, Any]) -> bool:
    """Queue `(model_type, node, payload)` for the batch instead of checking it now; False when
    no `deferring_rules` block is open."""
    if not _QUEUED:
        return False
    _QUEUED[-1].append((model_type, node, payload))
    return True


def deferring_errors_active() -> bool:
    """Whether a `deferring_errors` block is open: errors are collected, not refused."""
    return bool(_DEFERRED)


def collect_deferred_errors(findings: Any) -> bool:
    """Extend the `deferring_errors` collection with `findings`; False when none is open."""
    if not _DEFERRED:
        return False
    _DEFERRED[-1].extend(findings)
    return True


def check_entering(store_path: Path, model_type: type, model_name: str, doc_name: str, payload: dict[str, Any]) -> list[dict[str, Any]]:
    """Raise `SLDBRuleViolationError` when `payload` as `model_name:doc_name` breaks an `on_write`
    rule (collected instead inside `deferring_errors`; queued inside `deferring_rules`).
    Returns the write's alerts."""
    if queue_rule_check(model_type, f"{model_name}:{doc_name}", payload):
        return []
    try:
        return check_on_write(store_path, model_type, f"{model_name}:{doc_name}", payload)
    except SLDBRuleViolationError as exc:
        if not _DEFERRED:
            raise
        _DEFERRED[-1].extend(exc.findings)
        return []


def check_entering_text(store_path: Path, model_type: type, model_name: str, doc_name: str, text: str, force: bool = False) -> list[dict[str, Any]]:
    """The same, for a file's text: its payload is what the model extracts from it. A file the
    model cannot extract (tracked with `force`) has no payload to read and is not evaluated."""
    try:
        payload = extract_model_data(model_type, text)
    except Exception as exc:  # noqa: BLE001 - pydantic or extractor errors alike
        if force:
            return []
        raise SLDBValidationError(f"{model_name}:{doc_name}: does not validate under {model_type.__name__}: {exc}") from exc
    return check_entering(store_path, model_type, model_name, doc_name, payload)
