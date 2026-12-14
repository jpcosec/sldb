"""Which ViewDoc node a name means, and its file read from the store that tracks it (H9).

A ViewDoc may live in the calling store or in a store it links to (DA4: deskops' views ship
only in its package store). The composed index names a linked one `<link>:ViewDoc:<name>`
and stamps every node with `facets.source.store_path`, the `.sldb` that contributed it: the
file is read from that store's root, through the read guard (`sldb.store.source_read`)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.api.stores.store_surroundings import unbuilt
from sldb.core.exceptions import SLDBDocumentTargetError, SLDBStoreError
from sldb.models.notation.view_doc import ViewDoc
from sldb.runtime.validation import extract_model_data
from sldb.store.layout import project_root
from sldb.store.source_guard import aggregate_text, target_text

VIEW_MODEL = "ViewDoc"


def view_node(index: Any, name: str, store_path: Path | None = None) -> Any:
    """The ViewDoc node `name` means: the local one first, else the only linked one with that
    name; `<link>:<name>` names a linked one directly. Several linked = ambiguous, an error.
    With `store_path`, a name no node answers on a store that was never built (`store/unbuilt`)
    is `SLDBStoreError` telling to build it, not an unknown view."""
    local = index.node(f"{VIEW_MODEL}:{name}")
    if local is not None and local.node_type == VIEW_MODEL:
        return local
    found = [n for n in index.nodes_of_type(VIEW_MODEL) if n.semantics.get("store") and name in (bare_name(n), qualified_name(n))]
    if len(found) != 1:
        _no_single_view(name, found, store_path)
    return found[0]


def _no_single_view(name: str, found: list[Any], store_path: Path | None) -> None:
    """Raise for a view name that several linked views answer, or none.

    Raises:
        SLDBDocumentTargetError: the name is ambiguous or unknown.
        SLDBStoreError: no view answers and the store was never built.
    """
    if len(found) > 1:
        stores = ", ".join(sorted(n.semantics["store"] for n in found))
        raise SLDBDocumentTargetError(f"Ambiguous view: {name} (linked in {stores})")
    if store_path is not None and unbuilt(store_path) is not None:
        raise SLDBStoreError("store index not built: run `sldb stores build`")
    raise SLDBDocumentTargetError(f"Unknown view: {name}")


def bare_name(node: Any) -> str:
    """The view's name, without the link it comes through."""
    return node.semantics["export_id"].split(":", 1)[1]


def qualified_name(node: Any) -> str:
    """`<link>:<name>` for a linked view, `<name>` for a local one."""
    store = node.semantics.get("store")
    return f"{store}:{bare_name(node)}" if store else bare_name(node)


def view_store(node: Any) -> Path:
    """The `.sldb` of the store that tracks the node (the linked one for a linked view)."""
    return Path(node.facets["source"]["store_path"])


def read_view_node(node: Any) -> ViewDoc:
    """The ViewDoc extracted from its file, under the root of the store that tracks it; a path
    that leaves that root or is a symlink is not read (`SLDBDocumentTargetError` naming its
    finding, `store/path-outside-root` or `store/symlink-not-read`)."""
    root = project_root(view_store(node))
    text = target_text(root, root / node.semantics["path"], f"{VIEW_MODEL}:{qualified_name(node)}")
    return ViewDoc.model_validate(extract_model_data(ViewDoc, text))


def readable_view_node(node: Any) -> ViewDoc | None:
    """`read_view_node` for a listing: a path the read guard refuses is warned and gives None."""
    root = project_root(view_store(node))
    text = aggregate_text(root, root / node.semantics["path"], f"{VIEW_MODEL}:{qualified_name(node)}")
    return ViewDoc.model_validate(extract_model_data(ViewDoc, text)) if text is not None else None
