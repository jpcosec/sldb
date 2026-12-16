"""Why a ref names no runtime document (`runtime_document`): the document its model rejected,
its model that could not be imported, a file that could not be read, or nothing at all."""

from __future__ import annotations

from pathlib import Path
from typing import Any
from sldb.stores.doc_ref import matches_doc_ref, unlinked_alias
from sldb.stores.store_links import find_link
from sldb.core.exceptions import SLDBDocumentTargetError
from sldb.store.layout import project_root
from sldb.store.source_guard import unread_line


def refuse_missing(store_path: Path, alias: str | None, ref: str, doc_ref: str, invalid: Any, unresolved: Any, scoped: Any) -> None:
    """Raise the most telling error for a ref no runtime document matches: rejected, its model
    unimportable, unreadable, or unknown."""
    _refuse_invalid(ref, invalid, scoped)
    _refuse_unresolved(ref, unresolved, scoped)
    _refuse_unread(store_path, alias, ref)
    raise SLDBDocumentTargetError(_unknown_target(store_path, doc_ref, alias))


def _refuse_unread(store_path: Path, alias: str | None, ref: str) -> None:
    """A tracked document the read guard refuses is not loaded (`store.query`): when `ref` names
    one, fail with its finding (`store/path-outside-root`, `store/symlink-not-read`), not as unknown."""
    from sldb.stores.declared_includes import tracked_rows

    scoped = store_path if alias is None else Path(find_link(store_path, alias)["resolved"])
    root = project_root(scoped)
    for model, path, name in tracked_rows(scoped, root):
        if matches_doc_ref(ref, name, path, model) and (line := unread_line(root, root / path, f"{model}:{name}")) is not None:
            raise SLDBDocumentTargetError(line)


def _refuse_invalid(ref: str, invalid: list[tuple[str, str, str, str]], scoped: Path) -> None:
    """A tracked document the tolerant load left out because its model rejects it: when `ref`
    names one, fail naming its path and the rejection, not as unknown (the name comes from
    the tracked rows, since a rejected document carries only its path and model)."""
    if not invalid:
        return
    from sldb.stores.declared_includes import tracked_rows

    names = {path: name for _model, path, name in tracked_rows(scoped, project_root(scoped))}
    for path, model, message, _store in invalid:
        if matches_doc_ref(ref, names.get(path, Path(path).stem), path, model):
            raise SLDBDocumentTargetError(f"{path}: {message}")


def _refuse_unresolved(ref: str, unresolved: list, scoped: Path) -> None:
    """A tracked document whose model was not imported (`store.query` left it out silently):
    when `ref` names one, fail naming the model, its store and the original exception (with
    its chained cause, e.g. the missing dependency) instead of as unknown."""
    if not unresolved:
        return
    from sldb.stores.declared_includes import tracked_rows

    rows = tracked_rows(scoped, project_root(scoped))
    for model, _model_ref, store_name, _store_path, reason in unresolved:
        if not any(row_model == model and matches_doc_ref(ref, name, path, row_model) for row_model, path, name in rows):
            continue
        raise SLDBDocumentTargetError(f"could not import model {model} of store {store_name}: {_import_detail(reason)}")


def _import_detail(reason: Exception) -> str:
    """The import failure, with its cause when the message does not already say it."""
    detail = str(reason)
    cause = getattr(reason, "__cause__", None)
    return f"{detail.rstrip('.')}: {cause}" if cause is not None and str(cause) not in detail else detail


def _unknown_target(store_path: Path, doc_ref: str, alias: str | None) -> str:
    prefix = unlinked_alias(store_path, doc_ref) if alias is None else None
    hint = f" (no linked store named '{prefix}')" if prefix else ""
    return f"Unknown document target: {doc_ref}{hint}"
