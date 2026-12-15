"""Joining, committing and leaving an open transaction (`transaction`): nested blocks over the
same store share one state; the outermost checks the store hash, runs deferred work on commit,
and rolls every touched file back when the block raises."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Iterator

from sldb.stores.documents.transaction_state import _OPEN, TransactionState, active_state
from sldb.stores.open_store import open_store
from sldb.stores.store_fingerprint import require_store_hash
from sldb.store.edge_index.composed_disk import hold_persistence, release_persistence


def opened_block(state: Any, expected_store_hash: str | None) -> Iterator[Any]:
    """The block's `Transaction`; the outermost block checks the store hash on entry and, when
    deferred, runs the `on_write` rules and index rebuilds on commit."""
    from sldb.stores.documents.transaction import (
        Transaction,  # transaction imports this module
    )

    if state.depth == 1:
        require_store_hash(state.store_path, expected_store_hash)
    yield Transaction(state)
    if state.depth == 1 and state.defer_reindex:
        _flush_deferred(state)


def join_transaction(store: str | Path | None, pythonpath: str | None, defer_reindex: bool, via: str | None = None, authority: str | None = None) -> TransactionState:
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
    from sldb.stores.schema.model_registry.model_reference import resolve_model_ref
    from sldb.stores.rules.rules_on_write import check_on_write_batch
    from sldb.store.ops import flush_deferred_indexes

    check_on_write_batch(state.store_path, state.pending_writes)
    flush_deferred_indexes(state.store_path, state.root, state.pending_models.values(), resolve_model_ref, state.pythonpath)
    state.pending_writes.clear()
    state.pending_models.clear()


def leave_transaction(state: TransactionState, exc: BaseException | None) -> None:
    state.depth -= 1
    if state.depth:
        return
    _OPEN.pop(str(state.location.store_path.resolve()), None)
    release_persistence(state.location.store_path)
    if exc is not None:
        state.rollback(exc)
