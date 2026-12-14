"""Los modelos declarados que llegan de un store recién enlazado y se aplican al enlazarlo."""

from __future__ import annotations

from pathlib import Path

from sldb.store.io import load_store_index


def apply_models_from_link(store_path: Path, root: Path, link_name: str) -> None:
    """Inherit the declared models that come from `link_name` and track their declared files.

    A store opened while that link was absent skipped those models (`build/link-missing`);
    linking it now applies them and the declared includes, so repairing the link is enough
    and no separate `stores build` is needed.
    """
    from sldb.api.stores.apply_declaration import apply_includes  # apply_declaration imports link_store
    from sldb.api.stores.apply_declared_models import apply_models

    declaration = _unregistered_declaration(store_path, link_name)
    if declaration is not None:
        apply_models(store_path, root, declaration)
        apply_includes(store_path, root, declaration)


def _unregistered_declaration(store_path: Path, link_name: str):
    """La declaración del store si trae modelos de `link_name` que el índice todavía no registró."""
    from sldb.api.stores.store_declaration import declaration_path, load_declaration

    if not declaration_path(store_path).is_file():
        return None
    declaration = load_declaration(store_path)
    registered = {m.name for m in load_store_index(store_path).models}
    unregistered = any(m.get("origin") == link_name and m["name"] not in registered for m in declaration.models)
    return declaration if unregistered else None
