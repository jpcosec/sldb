"""Tracking a declaration's pending files as one batch (`apply_includes`): each file is
tracked with its derived rebuilds, its declaration entry and its `on_write` rules deferred,
then the model summaries and derived indexes are rebuilt once, the batch is declared once
and the queued rules run in a single pass over the batch. Tracking (and rebuilding edges)
per document made the cost of a declaration quadratic in its files."""

from __future__ import annotations

from pathlib import Path

from sldb.stores.declaration_sync import declare_tracked_many
from sldb.stores.documents.on_write_gate import collect_deferred_errors, deferring_rules
from sldb.stores.documents.track_document_file import track_document_file
from sldb.stores.rules.rules_on_write import check_on_write_batch
from sldb.stores.schema.model_registry.load_registered_model import load_registered_model
from sldb.stores.schema.model_registry.model_reference import resolve_model_ref
from sldb.core.exceptions import SLDBRuleViolationError
from sldb.store.ops import flush_deferred_indexes


def track_includes_batch(store_path: Path, root: Path, new: list[tuple[str, str, str]]) -> None:
    """Track every `(model, path, name)` row, flushing indexes, declaration and `on_write` rules once."""
    models = _models_of(store_path, root, new)
    done: list[tuple[str, str, str]] = []
    with deferring_rules() as queued:
        try:
            _track_each(store_path, root, new, done)
        finally:
            _flush_if_done(store_path, root, models, done)
    _check_queued(store_path, queued)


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
