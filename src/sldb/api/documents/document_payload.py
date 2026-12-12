"""One tracked document's runtime record and payload addressing, api-side.

``runtime_document`` narrows ``load_runtime_documents`` to one document by name,
path or ``Model/name``, optionally behind ``alias:`` for a linked store; it is the one
resolver the CLI's ``resolve_runtime_doc`` and the serve routes share. ``leaf_paths`` names every
addressable field of a payload with the dotted paths ``deep_get`` reads.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.api.model_registry.model_reference import resolve_model_ref
from sldb.api.stores.doc_ref import LOCAL, matches_doc_ref, qualifier, split_doc_ref
from sldb.api.stores.store_links import find_link
from sldb.core.exceptions import SLDBDocumentTargetError
from sldb.store.layout import project_root
from sldb.store.query import load_runtime_documents
from sldb.store.source_guard import unread_line


def runtime_document(store_path: Path, pythonpath: str | None, doc_ref: str) -> Any:
    """The RuntimeDocument of one doc; unknown or ambiguous refs raise SLDBDocumentTargetError.

    `alias:ref` reads only the store directly linked under `alias` (see `sldb.api.stores.doc_ref`);
    a bare ref reads only the local store. The load is tolerant (`accepted_only`): a document
    its model rejects does not abort resolving a sound neighbour, and when the ref names the
    rejected document itself the error names its path and the model's rejection, because no
    runtime document exists for it to resolve to. When the ref names a tracked document whose
    model could not be imported at all, the error names the model, its store and the original
    import failure instead of an unknown target.
    """
    alias, ref = split_doc_ref(store_path, doc_ref)
    docs, invalid, unresolved, scoped = _scoped_documents(store_path, alias, pythonpath)
    candidates = [doc for doc in docs if matches_doc_ref(ref, doc.name, doc.path, doc.model_name)]
    if not candidates:
        _refuse_invalid(ref, invalid, scoped)
        _refuse_unresolved(ref, unresolved, scoped)
        _refuse_unread(store_path, alias, ref)
        raise SLDBDocumentTargetError(_unknown_target(doc_ref, alias))
    if len(candidates) > 1:
        raise SLDBDocumentTargetError(f"Ambiguous document target '{doc_ref}'. Use 'Model/DocName' or a tracked path.")
    return candidates[0]


def _refuse_unread(store_path: Path, alias: str | None, ref: str) -> None:
    """A tracked document the read guard refuses is not loaded (`store.query`): when `ref` names
    one, fail with its finding (`store/path-outside-root`, `store/symlink-not-read`), not as unknown."""
    from sldb.api.stores.declared_includes import tracked_rows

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
    from sldb.api.stores.declared_includes import tracked_rows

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
    from sldb.api.stores.declared_includes import tracked_rows

    rows = tracked_rows(scoped, project_root(scoped))
    for model, _model_ref, store_name, _store_path, reason in unresolved:
        if not any(row_model == model and matches_doc_ref(ref, name, path, row_model) for row_model, path, name in rows):
            continue
        detail = str(reason)
        cause = getattr(reason, "__cause__", None)
        if cause is not None and str(cause) not in detail:
            detail = f"{detail.rstrip('.')}: {cause}"
        raise SLDBDocumentTargetError(f"could not import model {model} of store {store_name}: {detail}")


def _scoped_documents(store_path: Path, alias: str | None, pythonpath: str | None) -> tuple[list[Any], list[tuple[str, str, str, str]], list, Path]:
    """The sound documents of the scoped store, each rejected one as (path, model, message,
    store), each model that did not resolve as `load_runtime_documents` reports it, and the
    scoped store path itself."""
    if alias is None:
        scoped, store_name = store_path, "local"
    else:
        link = find_link(store_path, alias)
        if link["status"] != "ok":
            raise SLDBDocumentTargetError(f"Linked store '{alias}' is {link['status']}: {link['resolved']}")
        scoped, store_name = Path(link["resolved"]), alias
    rejected: list[tuple[str, str, str, str]] = []
    unresolved: list = []
    docs = load_runtime_documents(scoped, resolve_model_ref, pythonpath, accepted_only=True, rejected=rejected, unresolved=unresolved, store_name=store_name)
    return docs, rejected, unresolved, scoped


def _unknown_target(doc_ref: str, alias: str | None) -> str:
    prefix = qualifier(doc_ref)
    hint = f" (no linked store named '{prefix}')" if alias is None and prefix not in (None, LOCAL) else ""
    return f"Unknown document target: {doc_ref}{hint}"


def leaf_paths(payload: dict[str, Any]) -> list[str]:
    """Every leaf address (dotted path) of a payload, shallow lists by index."""
    paths: list[str] = []
    _walk(payload, "", paths)
    return [path for path in paths if path]


def _walk(value: Any, prefix: str, paths: list[str]) -> None:
    if isinstance(value, dict):
        _walk_mapping(value, prefix, paths)
        return
    if isinstance(value, list):
        _walk_sequence(value, prefix, paths)
        return
    paths.append(prefix)


def _walk_mapping(value: dict[str, Any], prefix: str, paths: list[str]) -> None:
    if not value and prefix:
        paths.append(prefix)
        return
    for key, item in value.items():
        _walk(item, f"{prefix}.{key}" if prefix else key, paths)


def _walk_sequence(value: list[Any], prefix: str, paths: list[str]) -> None:
    if not value and prefix:
        paths.append(prefix)
        return
    for index, item in enumerate(value):
        _walk(item, f"{prefix}.{index}", paths)