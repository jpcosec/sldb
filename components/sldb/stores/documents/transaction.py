"""Several document writes undone together: `transaction(store)` opens a `Transaction` whose
operations write at once (what one writes, the next reads) and whose rollback, when the block
raises, puts every touched file back: the Markdown, the index entries and the derived shards.
`RollbackError` lives in `sldb.store.io.rollback` and is re-exported here (docs/architecture/transactions.md)."""

from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from sldb.stores.documents import transaction_ops as ops
from sldb.stores.documents.document_reference import DocumentReference
from sldb.stores.documents.transaction_lifecycle import (
    join_transaction,
    leave_transaction,
    opened_block,
)
from sldb.stores.documents.transaction_state import TransactionState, active_state
from sldb.stores.stale_refresh import stale_checked_once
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
    state = join_transaction(store, pythonpath, defer_reindex, via, authority)
    try:
        with stale_checked_once(state.store_path), index_transaction(state.store_path):
            yield from opened_block(state, expected_store_hash)
    except BaseException as exc:
        leave_transaction(state, exc)
        raise
    leave_transaction(state, None)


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
