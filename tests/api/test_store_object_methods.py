"""The store operations a consumer uses are methods of a store object, reached from `sldb.api`.

`StoreLocation` holds the layout and index reads that need only the store's directory;
`DeclaredStore` adds what reads or changes the store through `.sldb/store.yaml`.
"""

from __future__ import annotations

import sldb.api as api
from sldb.api import DeclaredStore, StoreLocation


def test_at_takes_the_project_root_from_the_store_directory(api_store):
    location = StoreLocation.at(api_store.store)
    assert location.project_root == api_store.root.resolve()
    assert location.semantic_index_path().name == "semantic_index.yaml"
    assert location.edges_shards_dir("TicketDoc").name == "TicketDoc"


def test_location_reads_the_tracked_documents_and_the_semantic_index(api_store):
    location = StoreLocation.at(api_store.store)
    assert location.indexed_documents() == [{"name": "login", "model": "TicketDoc", "path": "login.md"}]
    assert location.load_semantic_index() is not None


def test_declared_store_declares_saves_and_reloads(api_store):
    store = DeclaredStore.at(api_store.store)
    declaration = store.declare()
    assert [m["name"] for m in declaration.models] == ["TicketDoc"]
    assert store.save_declaration(declaration) == store.declaration_path()
    assert store.load_declaration() == declaration


def test_declared_store_tracks_a_declared_file_once(api_store):
    store = DeclaredStore.at(api_store.store)
    api_store.write_document("logout", {"title": "Logout", "status": "closed", "tags": []})
    declaration = store.declare().model_copy(update={"include": [{"model": "TicketDoc", "glob": "*.md"}]})
    assert store.apply_includes(declaration) == ["logout.md"]
    assert store.apply_includes(declaration) == []
    assert ("TicketDoc", "logout.md", "logout") in store.tracked_rows()


def test_the_single_operations_of_their_module_are_public():
    for name in ("DeclaredStore", "has_rules", "install_merge_driver", "federated_stores"):
        assert name in api.__all__ and callable(getattr(api, name))


def test_a_file_tracked_under_another_model_is_not_pending_again(api_store):
    store = DeclaredStore.at(api_store.store)
    api_store.write_document("logout", {"title": "Logout", "status": "closed", "tags": []})
    broader = store.declare().model_copy(update={"include": [{"model": "BroaderDoc", "glob": "*.md"}]})
    assert [path for _, path, _ in store.pending_includes(broader)] == ["logout.md"]
