"""POST /save: single-document write (legacy) and batched optimistic writes.

The batch is checked here for its HTTP contract (shape, ids, stale `expected`, targets) and
handed whole to ``sldb.api.apply_batch``, which prevalidates it against the models and writes
it in one transaction: a failure halfway rolls every change back (``rolled_back: true``);
nothing is saved partially any more. Nothing of the store is reimplemented here.
"""

from __future__ import annotations

import threading
from collections import Counter
from pathlib import Path
from typing import Any

from sldb.stores.schema.model_registry.model_reference import resolve_model_ref
from sldb.cli.serve.save_apply import apply_prepared
from sldb.cli.serve.save_errors import bad
from sldb.cli.serve.save_plan import prevalidate
from sldb.cli.serve.save_single import save_single
from sldb.store.query import load_runtime_documents

SAVE_LOCK = threading.RLock()
_CHANGE_LIMIT = 500


def save_request(request: dict[str, Any], store_path: Path, project_root: Path, pythonpath: str) -> tuple[dict[str, Any], int]:
    with SAVE_LOCK:
        if "changes" in request:
            return batch_save(request, store_path, project_root, pythonpath)
        return save_single(request, store_path, pythonpath)


def batch_save(request: dict[str, Any], store_path: Path, project_root: Path, pythonpath: str) -> tuple[dict[str, Any], int]:
    if not batch_shape(request):
        return bad("Lista de cambios inválida.")
    docs = load_runtime_documents(store_path, resolve_model_ref, pythonpath)
    current = current_by_selector(docs)
    prepared, error = prepare_batch(request["changes"], current, docs, store_path, project_root, pythonpath)
    if error is not None:
        return error
    return apply_prepared(prepared, store_path, pythonpath)


def current_by_selector(docs: list[Any]) -> dict[str, Any]:
    """Live documents keyed by every id a change may carry.

    `Model/name` (and the tracked path) always resolve; the bare name only
    when a single model holds it, so two homonyms never collapse onto the
    first one loaded. A change naming a bare homonym then finds nothing
    here and is rejected as stale instead of writing the wrong document.
    """
    counts = Counter(doc.name for doc in docs)
    current: dict[str, Any] = {}
    for doc in docs:
        current[f"{doc.model_name}/{doc.name}"] = doc
        current[doc.path] = doc
        if counts[doc.name] == 1:
            current[doc.name] = doc
    return current


def batch_shape(request: dict[str, Any]) -> bool:
    changes = request.get("changes")
    return isinstance(changes, list) and len(changes) <= _CHANGE_LIMIT


def prepare_batch(changes: list[Any], current: dict[str, Any], docs: list[Any], store_path: Path, project_root: Path, pythonpath: str) -> tuple[list[tuple[dict[str, Any], Any, Path | None]], tuple[dict[str, Any], int] | None]:
    seen, prepared, batch_creates = set(), [], Counter()
    for change in changes:
        step, error = prepare_step(change, seen, current, docs, store_path, project_root, pythonpath, batch_creates)
        if error is not None:
            return [], error
        prepared.append(step)
    return prepared, None


def prepare_step(change: Any, seen: set[str], current: dict[str, Any], docs: list[Any], store_path: Path, project_root: Path, pythonpath: str, batch_creates: Counter[str] | None = None) -> tuple[tuple[dict[str, Any], Any, Path | None] | None, tuple[dict[str, Any], int] | None]:
    name, error = change_name(change, seen)
    if error is not None:
        return None, error
    if (error := _mark_seen(name, current, seen)) is not None:
        return None, error
    path, error = prevalidate(change, name, current, docs, store_path, project_root, pythonpath, batch_creates)
    if error is not None:
        return None, error
    return (change, current.get(name), path), None


def _mark_seen(name: str, current: dict[str, Any], seen: set[str]) -> tuple[dict[str, Any], int] | None:
    """Mark a change's canonical id as taken in this batch; a repeat (under any spelling) is refused."""
    existing = current.get(name)
    canonical = f"{existing.model_name}/{existing.name}" if existing is not None else name
    if canonical in seen:
        return bad("Identificador duplicado o inválido.")
    seen.add(canonical)
    return None


def change_name(change: Any, seen: set[str]) -> tuple[str | None, tuple[dict[str, Any], int] | None]:
    name = change.get("id") if isinstance(change, dict) else None
    if not isinstance(name, str) or name in seen:
        return None, bad("Identificador duplicado o inválido.")
    return name, None

