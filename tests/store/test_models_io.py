import pytest
from sldb.store.models import (
    DocSections,
    DocumentEntry,
    DocumentsIndex,
    ModelEntry,
    ModelsIndex,
    PredicateEntry,
    SectionContextRecord,
    SectionsIndex,
    StoreEntry,
    StoreIndex,
)
from sldb.store.io import (
    load_sections_index,
    load_store_index,
    save_models_index,
    save_sections_index,
    save_store_index,
    load_documents_index,
    load_models_index,
    save_documents_index,
)
from sldb.store.io import index_db
from sldb.store.layout import store_index_path


def test_store_index_roundtrip(tmp_path):
    index = StoreIndex(
        stores=[StoreEntry(name="shared", path="~/.sldb")],
        models=[
            ModelEntry(
                name="Book",
                model_ref="myapp.models:Book",
                path="src/models/book.py",
                models_index=".sldb/models/Book.yaml",
            )
        ],
        predicates=[
            PredicateEntry(name="implements", axis="HOW", description="Implements")
        ],
        hash_a="abc123",
    )
    save_store_index(tmp_path, index)
    assert load_store_index(tmp_path) == index
    assert index_db.read(index_db.key_of(store_index_path(tmp_path))) is not None


def test_store_index_empty_defaults(tmp_path):
    save_store_index(tmp_path, StoreIndex())
    loaded = load_store_index(tmp_path)
    assert loaded.stores == []
    assert loaded.models == []
    assert loaded.predicates == []
    assert loaded.hash_a == ""


def test_models_index_roundtrip(tmp_path):
    index = ModelsIndex(
        name="Dictionary",
        model_ref="myapp.models:Dictionary",
        path="src/models/dictionary.py",
        documents_index=".sldb/documents/Dictionary.yaml",
        hash_b="def456",
    )
    path = tmp_path / ".sldb" / "core" / "models" / "Dictionary.yaml"
    save_models_index(path, index)
    assert load_models_index(path) == index


def test_documents_index_roundtrip(tmp_path):
    index = DocumentsIndex(
        documents=[
            DocumentEntry(name="en", path="content/en.md", hash_c="aaa", hash_d="bbb"),
        ]
    )
    path = tmp_path / "docs.yaml"
    save_documents_index(path, index)
    assert load_documents_index(path) == index


def test_load_store_index_missing_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_store_index(tmp_path / "nonexistent")


def test_save_creates_parent_dirs(tmp_path):
    # PLAN 15 capa 7: an empty index shards out nothing, so nothing is created for it any
    # more (there is no document to have a shard) — a non-empty one still needs its shard's
    # own parent directories made.
    path = tmp_path / "a" / "b" / "docs.yaml"
    save_documents_index(path, DocumentsIndex(documents=[DocumentEntry(name="en", path="content/en.md", hash_c="aaa", hash_d="bbb")]))
    assert load_documents_index(path).documents[0].name == "en"


def test_sections_index_roundtrip(tmp_path):
    index = SectionsIndex(
        documents=[
            DocSections(
                doc_name="roadmap",
                sections=[
                    SectionContextRecord(
                        path="roadmap",
                        title="Roadmap",
                        breadcrumbs=["Roadmap"],
                        about=["Roadmap", "roadmap"],
                        semantic_tags=["doc"],
                    ),
                ],
            ),
        ]
    )
    # The path is the key (`<store>/runtime/sections/<model>.yaml`): its rows live in the
    # store's SQLite index, so the store is three parents up, inside tmp_path.
    (tmp_path / ".sldb").mkdir()
    path = tmp_path / ".sldb" / "runtime" / "sections" / "Roadmap.yaml"
    save_sections_index(path, index)
    loaded = load_sections_index(path)
    assert loaded == index
    assert loaded.documents[0].sections[0].title == "Roadmap"


def test_sections_index_empty_defaults(tmp_path):
    loaded = load_sections_index(tmp_path / "nonexistent.yaml")
    assert loaded.documents == []
