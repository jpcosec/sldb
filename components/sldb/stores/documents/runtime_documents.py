"""Bulk runtime load through sldb.api: every tracked document, payload and both hashes.

``sldb r…``/serve consumers used to import ``sldb.store.query.load_runtime_documents``
directly; this wrapper supplies the model resolver the store function takes as a parameter,
so a consumer names only a store path, an optional pythonpath and whether to follow links.

One document its model rejects used to abort the whole load with a ValidationError that named
no file. By default (``on_invalid="raise"``) it still aborts, as an SLDBValidationError whose
message starts with the document's path; ``on_invalid="skip"`` returns the sound documents and
names the rejected ones instead (``RuntimeDocuments``).

A model that does not resolve at all used to be skipped without a word, so the same load could
return fewer documents before something imported the model than after. Now ``on_invalid="skip"``
also names each such model in ``RuntimeDocuments.unresolved_models`` (with the original
resolution exception), and the default mode emits one ``warnings.warn`` per unresolved model
naming its ``model_ref`` and store; the document list does not change shape either way.
"""

from __future__ import annotations

import warnings
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal, overload

from pydantic import ValidationError

from sldb.stores.documents.invalid_document import InvalidDocument
from sldb.stores.documents.unresolved_model import UnresolvedModel
from sldb.stores.schema.model_registry.model_reference import resolve_model_ref
from sldb.core.exceptions import SLDBValidationError
from sldb.store.query import load_runtime_documents as _load_runtime_documents

__all__ = ["InvalidDocument", "RuntimeDocuments", "UnresolvedModel", "load_runtime_documents"]


@dataclass
class RuntimeDocuments:
    """What ``load_runtime_documents(..., on_invalid="skip")`` returns: the documents that
    load, the ones left out because their model rejects them, and the models that did not
    resolve at all (whose documents are all left out)."""

    documents: list[Any] = field(default_factory=list)
    invalid: list[InvalidDocument] = field(default_factory=list)
    unresolved_models: list[UnresolvedModel] = field(default_factory=list)


@overload
def load_runtime_documents(store_path: Path, pythonpath: str | None = ..., include_linked: bool = ..., on_invalid: Literal["raise"] = ...) -> list[Any]: ...
@overload
def load_runtime_documents(store_path: Path, pythonpath: str | None = ..., include_linked: bool = ..., *, on_invalid: Literal["skip"]) -> RuntimeDocuments: ...
def load_runtime_documents(store_path: Path, pythonpath: str | None = None, include_linked: bool = False, on_invalid: Literal["raise", "skip"] = "raise") -> list[Any] | RuntimeDocuments:
    """Every runtime document of `store_path`, extracted, with its two index hashes.

    `on_invalid="raise"` (default): a list, as always; a document its model rejects raises
    SLDBValidationError("<path>: <original message>"), and each model that does not resolve
    emits one `warnings.warn` naming its model_ref and store. `on_invalid="skip"`:
    RuntimeDocuments with the sound documents, each rejected one as InvalidDocument and
    each unresolved model as UnresolvedModel, without raising."""
    if on_invalid == "skip":
        return _skipping(store_path, pythonpath, include_linked)
    if on_invalid != "raise":
        raise ValueError(f"on_invalid must be 'raise' or 'skip', not {on_invalid!r}")
    return _raising(store_path, pythonpath, include_linked)


def _warn_unresolved(unresolved: list) -> None:
    for entry in unresolved:
        u = UnresolvedModel(*entry)
        warnings.warn(
            f"load_runtime_documents: could not resolve model {u.model_ref} ({u.model}) "
            f"in store {u.store} ({u.store_path}): {u.error}",
            UserWarning, stacklevel=3)


def _fail_invalid(exc: ValidationError, store_path: Path, pythonpath: str | None, include_linked: bool) -> None:
    invalid = _skipping(store_path, pythonpath, include_linked).invalid
    if not invalid:
        raise exc
    raise SLDBValidationError(f"{invalid[0].path}: {exc}", {"path": invalid[0].path, "model": invalid[0].model}) from exc


def _raising(store_path: Path, pythonpath: str | None, include_linked: bool) -> list[Any]:
    """The load as always; a rejected document raises SLDBValidationError naming its path,
    and each unresolved model warns by name instead of vanishing from the result."""
    unresolved: list = []
    try:
        documents = _load_runtime_documents(store_path, resolve_model_ref, pythonpath, include_linked=include_linked, unresolved=unresolved)
    except ValidationError as exc:
        _warn_unresolved(unresolved)
        _fail_invalid(exc, store_path, pythonpath, include_linked)
    _warn_unresolved(unresolved)
    return documents


def _skipping(store_path: Path, pythonpath: str | None, include_linked: bool) -> RuntimeDocuments:
    """The load with each rejected document left out and named (uncached, as `stores check`), and
    each model that does not resolve named with its original exception."""
    rejected: list[tuple[str, str, str, str]] = []
    unresolved: list = []
    documents = _load_runtime_documents(store_path, resolve_model_ref, pythonpath, include_linked=include_linked, accepted_only=True, rejected=rejected, unresolved=unresolved)
    return RuntimeDocuments(documents=documents, invalid=[InvalidDocument(*r) for r in rejected], unresolved_models=[UnresolvedModel(*r) for r in unresolved])
