"""Several document writes undone together: `transaction(store)` opens a `Transaction` whose
operations write at once (what one writes, the next reads) and whose rollback, when the block
raises, puts every touched file back: the Markdown, the index entries and the derived shards.
`RollbackError` lives in `sldb.store.io.rollback` and is re-exported here (docs/architecture/transactions.md)."""

from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from sldb.api.documents import transaction_ops as ops
from sldb.api.documents.document_reference import DocumentReference
from sldb.api.documents.transaction_state import _OPEN, TransactionState, active_state
from sldb.api.stores.open_store import open_store
from sldb.api.stores.store_fingerprint import require_store_hash
from sldb.api.stores.stale_refresh import stale_checked_once
from sldb.store.edge_index.composed_disk import hold_persistence, release_persistence
from sldb.store.io.lock import index_transaction
from sldb.store.io.rollback import RollbackError

__all__ = ["RollbackError", "Transaction", "active_state", "transaction"]


@contextmanager
def transaction(store: str | Path | None = None, pythonpath: str | None = None, *, defer_reindex: bool = False, expected_store_hash: str | None = None, via: str | None = None, authority: str | None = None) -> Iterator[Transaction]:
    """Open a transaction over a store; nested blocks over the same store join the open one.

    Every operation writes immediately and is visible to the next one. If the block raises,
    the outermost transaction restores every file its operations (and its nested blocks')
    touched, then forgets the in-memory caches; a nested block that raises defers to it.
    With `defer_reindex=True`, `on_write` rules and derived index rebuilds run once on commit.
    With `expected_store_hash` (a `StoreFingerprint.store_hash` read earlier), the outermost
    block refuses to open — `ConflictError`, nothing written — when the store root has moved.
    `via` and `authority` stamp the provenance of the documents the transaction writes
    (an operation's own `via`/`authority` wins over these); a nested block joining an
    open transaction keeps the outermost block's labels.
    """
    state = _join(store, pythonpath, defer_reindex, via, authority)
    try:
        with stale_checked_once(state.store_path), index_transaction(state.store_path):
            if state.depth == 1:
                require_store_hash(state.store_path, expected_store_hash)
            yield Transaction(state)
            if state.depth == 1 and state.defer_reindex:
                _flush_deferred(state)
    except BaseException as exc:
        _leave(state, exc)
        raise
    _leave(state, None)


def _join(store: str | Path | None, pythonpath: str | None, defer_reindex: bool, via: str | None = None, authority: str | None = None) -> TransactionState:
    state = active_state(store)
    if state is None:
        location = open_store(store)
        key = str(location.store_path.resolve())
        state = _OPEN.get(key)
        if state is None:
            state = _OPEN[key] = TransactionState(location, pythonpath, defer_reindex=defer_reindex, via=via, authority=authority)
            hold_persistence(location.store_path)  # the composed index stays in memory while it is open
    state.depth += 1
    return state


def _flush_deferred(state: TransactionState) -> None:
    if not state.pending_writes and not state.pending_models:
        return
    from sldb.api.model_registry.model_reference import resolve_model_ref
    from sldb.api.rules.rules_on_write import check_on_write_batch
    from sldb.store.ops import flush_deferred_indexes

    sp, root = state.store_path, state.root
    check_on_write_batch(sp, state.pending_writes)
    flush_deferred_indexes(sp, root, state.pending_models.values(), resolve_model_ref, state.pythonpath)
    state.pending_writes.clear()
    state.pending_models.clear()


def _leave(state: TransactionState, exc: BaseException | None) -> None:
    state.depth -= 1
    if state.depth:
        return
    _OPEN.pop(str(state.location.store_path.resolve()), None)
    release_persistence(state.location.store_path)
    if exc is not None:
        state.rollback(exc)


class Transaction:
    """The operations of one open transaction. Paths are relative to the project root (or
    absolute inside it); `ref` is a document name or its path as the store records it."""

    def __init__(self, state: TransactionState) -> None:
        self._state = state

    def create(self, model: str, name: str, payload: dict[str, Any], path: str | Path | None = None, via: str | None = None, authority: str | None = None) -> DocumentReference:
        """`create_document`; without `path`, beside the model's documents (`<root>/<model>/` for its first).
        `via`/`authority` override the transaction's provenance labels for this write."""
        if via is None and authority is None:
            return ops.create(self._state, model, name, payload, path)
        return ops.create(self._state, model, name, payload, path, via=via, authority=authority)

    def update(self, ref: str, payload: dict[str, Any], expected_source_hash: str | None = None, expected: Any = None, via: str | None = None, authority: str | None = None) -> DocumentReference:
        """`save_document_payload`, guarded: `expected_source_hash` against the entry's source
        hash, then `expected` against the current payload; a failed guard is a `ConflictError`.
        `via`/`authority` override the transaction's provenance labels for this write."""
        if via is None and authority is None:
            return ops.update(self._state, ref, payload, expected_source_hash, expected)
        return ops.update(self._state, ref, payload, expected_source_hash, expected, via=via, authority=authority)

    def delete(self, ref: str) -> DocumentReference:
        """`delete_document`: untrack and remove the file."""
        return ops.delete(self._state, ref)

    def move(self, ref: str, new_path: str | Path) -> DocumentReference:
        """`move_document`: the file moves, the name stays, the edges are rebuilt."""
        return ops.move(self._state, ref, new_path)

    def track(self, path: str | Path, model: str, name: str | None = None) -> DocumentReference:
        """`track_document_file`; `name` defaults to the file stem."""
        return ops.track(self._state, path, model, name)

    def untrack(self, ref: str) -> DocumentReference:
        """`untrack_document`: the file stays."""
        return ops.untrack(self._state, ref)

    def write_file(self, path: str | Path, data: bytes, expected_sha256: str | None = None) -> Path:
        """Write a file the store does not model; `expected_sha256` guards its current bytes."""
        return ops.write_file(self._state, path, data, expected_sha256)

    def record(self, path: str | Path) -> Path:
        """Snapshot a file the caller writes on its own, so the rollback restores it too."""
        return ops.record(self._state, path)
