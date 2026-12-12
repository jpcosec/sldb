"""Make a store match its declaration: links, models, predicates, then the tracked files.

Idempotent: what is already registered or tracked is left alone, so a rebuild of a current
store writes nothing new. What the store has and the declaration does not is reported, never
removed: a declaration is not a license to delete authored state.
"""

from __future__ import annotations

import logging
from pathlib import Path

from sldb.api.model_registry.add_model import add_model
from sldb.api.model_registry.inherit_model import inherit_model
from sldb.api.model_registry.model_reference import resolve_model_ref
from sldb.core.exceptions import SLDBModelError
from sldb.api.stores.declared_files import declared_files, rule_rows
from sldb.api.stores.declared_includes import tracked_rows
from sldb.api.stores.include_resolution import include_conflicts, store_bases
from sldb.api.stores.link_store import record_store_link
from sldb.api.stores.unlink_store import drop_link
from sldb.api.stores.declare_store import declare_store
from sldb.api.stores.store_declaration import StoreDeclaration, declaration_path, load_declaration, save_declaration
from sldb.api.stores.store_location import StoreLocation
from sldb.api.documents.track_document_file import track_document_file
from sldb.store.io import load_store_index, save_store_index
from sldb.store.model_import_root import import_root
from sldb.store.layout import store_exists
from sldb.store.link_path import resolve_link, resolve_link_path
from sldb.store.models import PredicateEntry
from sldb.store.model_origin import linked_store
from sldb.api.stores.unread_documents import warn_unread

logger = logging.getLogger(__name__)


def apply_links(store_path: Path, root: Path, declaration: StoreDeclaration) -> list[str]:
    """Link each declared store that is not linked yet, or re-point one that moved.

    A declared link whose store is absent (a sibling repository not checked out, as in a CI
    runner) is left unlinked instead of failing the build; `missing_links` names it."""
    current = {s.name: s.path for s in load_store_index(store_path).stores}
    absent = {link["name"] for link in missing_links(root, declaration)}
    changed = [link for link in declaration.links if current.get(link["name"]) != link["path"] and link["name"] not in absent]
    for link in changed:
        _record_declared(store_path, root, link, known=link["name"] in current)
    return [link["name"] for link in changed]


def missing_links(root: Path, declaration: StoreDeclaration) -> list[dict[str, str]]:
    """Declared links whose store does not exist, as `{name, path}`: an alert, not an error."""
    return [{"name": link["name"], "path": link["path"]} for link in declaration.links if not store_exists(resolve_link(root, link["name"], link["path"]))]


def _record_declared(store_path: Path, root: Path, link: dict[str, str], known: bool) -> None:
    """Record a declared link with its path as declared: where the store is on this machine
    (that path, or the catalog's entry for its name) is resolved on every read, not stored."""
    if known:
        drop_link(store_path, link["name"])
    record_store_link(store_path, root, resolve_link_path(root, link["path"]), link["name"], raw=link["path"])


def apply_models(store_path: Path, root: Path, declaration: StoreDeclaration) -> list[str]:
    """Register the declared models that are missing: local ones first, then the inherited.

    An inherited model whose origin store is not linked here (its declared link is
    absent on this machine, as `apply_links` already tolerates) is skipped with a
    `build/link-missing` warning naming the model and the alias, and the rest are
    applied: opening the store to repair the link (`stores list`/`stores add`) must
    not die building the index from the declaration. A local model whose declared
    `model_ref` no longer imports (its class was retired) is likewise skipped with a
    `build/model-missing` warning, so the store still opens with the rest and
    `models remove` can drop it from the declaration. Returns only the models applied.
    """
    registered = {m.name for m in load_store_index(store_path).models}
    missing = sorted((m for m in declaration.models if m["name"] not in registered), key=lambda m: bool(m.get("origin")))
    applied: list[str] = []
    for model in missing:
        if model.get("origin"):
            if linked_store(store_path, model["origin"]) is None:
                logger.warning("build/link-missing: skipping inherited model '%s': no store is linked as '%s' on this machine (see `sldb stores add`)", model["name"], model["origin"])
                continue
            inherit_model(store_path, f"{model['origin']}:{model['name']}")
        else:
            pythonpath = str(import_root(root, model["model_ref"], model.get("path", "")))
            try:
                add_model(store_path, model["model_ref"], pythonpath, canonical=bool(model.get("canonical")))
            except SLDBModelError as exc:
                logger.warning("build/model-missing: skipping model '%s': declared model_ref '%s' cannot be imported (%s); remove it from the declaration or restore the model class", model["name"], model["model_ref"], exc)
                continue
        applied.append(model["name"])
    return applied


def missing_models(store_path: Path, root: Path, declaration: StoreDeclaration) -> list[dict[str, str]]:
    """Declared local models not registered whose `model_ref` cannot be imported, as
    `{name, model_ref}`: an alert, not an error (the `build/model-missing` skip above)."""
    registered = {m.name for m in load_store_index(store_path).models} if store_exists(store_path) else set()
    missing = []
    for model in declaration.models:
        if model.get("origin") or model["name"] in registered:
            continue
        pythonpath = str(import_root(root, model["model_ref"], model.get("path", "")))
        try:
            resolve_model_ref(model["model_ref"], pythonpath)
        except SLDBModelError:
            missing.append({"name": model["name"], "model_ref": model["model_ref"]})
    return missing


def apply_predicates(store_path: Path, declaration: StoreDeclaration) -> bool:
    """Set the store's predicates to the declared ones plus sldb's own; True when they changed.

    sldb's own predicates (``init``'s defaults and one per builtin relation type) are not
    declared: a declaration that names none of them keeps them as the store has them, and one
    that names one of them sets it as declared.
    """
    from sldb.models.builtin_relation_types import BUILTIN_RELATION_TYPES
    from sldb.store.predicates import default_predicates

    index = load_store_index(store_path)
    own = {entry.name for entry in default_predicates()} | {spec["name"] for spec in BUILTIN_RELATION_TYPES}
    declared = [PredicateEntry(name=n, axis=v["axis"], description=v.get("description", "")) for n, v in declaration.predicates.items()]
    wanted = [entry for entry in index.predicates if entry.name in own and entry.name not in declaration.predicates] + declared
    if sorted(index.predicates, key=lambda p: p.name) == sorted(wanted, key=lambda p: p.name):
        return False
    save_store_index(store_path, index.model_copy(update={"predicates": wanted}))
    return True


def apply_includes(store_path: Path, root: Path, declaration: StoreDeclaration, *, defer_index: bool = False) -> list[str]:
    """Track every declared file the store does not track yet under its declared model and name.

    A file already tracked under another model is not pending: the store holds it once, and a
    narrower model chosen when it was tracked (`AtomAdrDoc` for a file a glob declares as
    `AtomDoc`) is not undone by tracking it again under the broader one. `undeclared` names a
    tracked model the declaration does not.
    """
    pending = pending_includes(store_path, root, declaration)
    new = [row for row in pending if warn_unread(root, root / row[1], row[1]) is None and (root / row[1]).is_file()]  # a symlink or an escape: named, not tracked
    if defer_index and new:
        from sldb.api.stores.index_sources import _write_rows

        _write_rows(store_path, new)
        return [path for _, path, _ in new]
    for model, path, name in new:
        track_document_file(store_path, model, root / path, name, str(root), force=True)
    return [path for _, path, _ in new]


def pending_includes(store_path: Path, root: Path, declaration: StoreDeclaration) -> list[tuple[str, str, str]]:
    """`(model, path, name)` of each declared file whose path the store does not track yet."""
    tracked = {path for _, path, _ in tracked_rows(store_path, root)}
    return [row for row in declared_files(root, declaration, store_bases(store_path)) if row[1] not in tracked]


def undeclared(store_path: Path, root: Path, declaration: StoreDeclaration) -> list[str]:
    """Tracked documents no include rule names: the declaration is missing them. A path in
    conflict (`store/include-conflict`) is declared, only not resolved, so it is not listed."""
    wanted = set(declared_files(root, declaration, store_bases(store_path)))
    conflicted = {c["path"] for c in include_conflicts(store_path, root)}
    return sorted(path for model, path, name in tracked_rows(store_path, root) if (model, path, name) not in wanted and path not in conflicted)


def missing_declared(root: Path, declaration: StoreDeclaration) -> list[str]:
    """Declared paths with no file: the declaration names something gone, and a build that
    tracked around it silently would rebuild a different store."""
    return sorted({path for _, _, path, _ in rule_rows(root, declaration) if not (root / path).is_file()})


class DeclaredStore(StoreLocation):
    """A store read and changed through its declaration, `.sldb/store.yaml`.

    The operations that take a store's directory and its project root together are its
    methods: `DeclaredStore.at(root / ".sldb").load_declaration()`.
    """

    def declaration_path(self) -> Path:
        """Where the store's declaration lives."""
        return declaration_path(self.store_path)

    def load_declaration(self) -> StoreDeclaration:
        """The store's declaration; a missing file is an error, not an empty store."""
        return load_declaration(self.store_path)

    def save_declaration(self, declaration: StoreDeclaration) -> Path:
        """Write the declaration in a stable, reviewable order."""
        return save_declaration(self.store_path, declaration)

    def declare(self) -> StoreDeclaration:
        """Links, models, predicates and include rules that reproduce the store as it is now."""
        return declare_store(self.store_path, self.project_root)

    def tracked_rows(self) -> list[tuple[str, str, str]]:
        """`(model, path, name)` of every tracked document, sorted."""
        return tracked_rows(self.store_path, self.project_root)

    def pending_includes(self, declaration: StoreDeclaration) -> list[tuple[str, str, str]]:
        """`(model, path, name)` of each declared file whose path the store does not track yet."""
        return pending_includes(self.store_path, self.project_root, declaration)

    def apply_includes(self, declaration: StoreDeclaration) -> list[str]:
        """Track every declared file that is not tracked yet under its declared model and name."""
        return apply_includes(self.store_path, self.project_root, declaration)
