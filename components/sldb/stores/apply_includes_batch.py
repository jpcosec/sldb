"""Tracking a declaration's pending files as one batch (`apply_includes`): the `on_write`
rules run in a single pass over the whole batch before anything is written, so a document
they reject (an `error` finding) leaves none of the batch registered, as tracking one by
one would; inside `deferring_errors` the batch is tracked whole and the findings are
collected instead. Each file is tracked with its derived rebuilds and its declaration
entry deferred, then the model summaries and derived indexes are rebuilt once and the
batch is declared once. Tracking (and rebuilding edges) per document made the cost of a
declaration quadratic in its files."""

from __future__ import annotations

from pathlib import Path

from sldb.stores.declaration_sync import declare_tracked_many
from sldb.stores.documents.on_write_gate import check_entering_text, collect_deferred_errors, deferring_errors_active, deferring_rules
from sldb.stores.documents.track_document_file import track_document_file
from sldb.stores.rules.rules_on_write import check_on_write_batch
from sldb.stores.schema.model_registry.load_registered_model import load_registered_model
from sldb.stores.schema.model_registry.model_reference import resolve_model_ref
from sldb.core.exceptions import SLDBRuleViolationError
from sldb.store.ops import flush_deferred_indexes
from sldb.store.source_read import read_source_text


def track_includes_batch(store_path: Path, root: Path, new: list[tuple[str, str, str]]) -> None:
    """Track every `(model, path, name)` row, flushing indexes and declaration once.

    Outside `deferring_errors` the `on_write` rules run before anything is tracked: a
    blocking error raises with none of the batch registered. Inside it, the batch is
    tracked whole and the queued rules' findings are collected there."""
    models = _models_of(store_path, root, new)
    if deferring_errors_active():
        _track_batch(store_path, root, new, models, check_after=True)
    else:
        _check_before_tracking(store_path, root, new, models)
        _track_batch(store_path, root, new, models, check_after=False)


def _track_batch(store_path: Path, root: Path, new: list[tuple[str, str, str]], models: dict, *, check_after: bool) -> None:
    done: list[tuple[str, str, str]] = []
    with deferring_rules() as queued:
        try:
            _track_each(store_path, root, new, done)
        finally:
            _flush_if_done(store_path, root, models, done)
    if check_after:
        _check_queued(store_path, queued)


def _check_before_tracking(store_path: Path, root: Path, new: list[tuple[str, str, str]], models: dict) -> None:
    with deferring_rules() as queued:
        _queue_each(store_path, root, new, models)
    _check_queued(store_path, queued)


def _queue_each(store_path: Path, root: Path, new: list[tuple[str, str, str]], models: dict) -> None:
    for model, path, name in new:
        registered = models[model]
        check_entering_text(store_path, registered.model_type, registered.entry.name, name, read_source_text(root / path), force=True)


def _track_each(store_path: Path, root: Path, new: list[tuple[str, str, str]], done: list[tuple[str, str, str]]) -> None:
    for model, path, name in new:
        track_document_file(store_path, model, root / path, name, str(root), force=True, defer_derived=True, defer_declaration=True)
        done.append((model, path, name))


def _flush_if_done(store_path: Path, root: Path, models: dict, done: list[tuple[str, str, str]]) -> None:
    if done:
        _flush_batch(store_path, root, models, done)


def _flush_batch(store_path: Path, root: Path, models: dict, done: list[tuple[str, str, str]]) -> None:
    flush_deferred_indexes(store_path, root, [(m.entry, m.model_type) for m in models.values()], resolve_model_ref, str(root))
    declare_tracked_many(store_path, root, done)


def _check_queued(store_path: Path, queued: list) -> None:
    if not queued:
        return
    try:
        check_on_write_batch(store_path, queued)
    except SLDBRuleViolationError as exc:
        if not collect_deferred_errors(exc.findings):
            raise


def _models_of(store_path: Path, root: Path, new: list[tuple[str, str, str]]) -> dict:
    models: dict = {}
    for model, _, _ in new:
        models.setdefault(model, load_registered_model(store_path, model, str(root)))
    return models
