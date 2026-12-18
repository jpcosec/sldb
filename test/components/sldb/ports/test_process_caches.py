"""Process caches are registered, bounded, and emptyable from `sldb.api`.

The synthetic-store test fills the large runtime caches the way opening a
store does (one entry set per store path) for N and for 4N stores: entry
counts are the deterministic proxy for the memory a long-lived process
would otherwise keep forever.
"""

from __future__ import annotations

import pytest

import sldb.api as api
from sldb.core.rules_language.predicate_parser import parse_predicate
from sldb.core.yaml_text import safe_load_text
from sldb.edges.project_graph.frontmatter_mapping import frontmatter_mapping
from sldb.ports.bounded_cache import BoundedCache
from sldb.ports.process_caches import process_cache_names, register_process_cache
from sldb.store import built_cache, runtime_cache, semantic_doc_tags


@pytest.fixture(autouse=True)
def _clean():
    api.forget_process_caches()
    yield
    api.forget_process_caches()


def test_bounded_cache_evicts_lru_globally_and_per_store():
    cache = BoundedCache(max_entries=5, per_store=2)
    for store in ("a", "b", "c"):
        for doc in range(4):
            cache[(store, doc)] = doc
    assert len(cache) <= 5
    assert all(sum(1 for k in cache if k[0] == s) <= 2 for s in "abc")
    cache[("a", 99)] = 99
    assert ("a", 99) in cache


def test_registered_cache_can_be_forgotten_by_hand():
    cache = register_process_cache("test.hand", {})
    cache["x"] = 1
    try:
        assert "test.hand" in process_cache_names()
        api.forget_process_caches()
        assert cache == {}
    finally:
        api.forget_process_caches()


def test_forget_process_caches_empties_every_registered_cache():
    frontmatter_mapping("---\nid: a\n---\n\nbody\n")
    safe_load_text("a: 1\n")
    parse_predicate("has(x)")
    runtime_cache._DOCS[(("/some/store/.sldb", "doc.md"))] = object()
    runtime_cache._STORES[(("/some/store/.sldb", "s"))] = ((), [])
    built_cache._MEM["/some/store/.sldb"] = {"k": "v"}
    api.forget_process_caches()
    assert runtime_cache._DOCS == {} and runtime_cache._STORES == {}
    assert built_cache._MEM == {}
    from sldb.core import yaml_text
    from sldb.edges.project_graph import frontmatter_mapping as fm
    assert yaml_text._PARSED == {} and fm._PARSED == {}
    assert parse_predicate.cache_info().currsize == 0
    assert frontmatter_mapping("---\nid: a\n---\n\nbody\n") == {"id": "a"}


def test_forget_one_store_keeps_the_others(tmp_path):
    proj_a, proj_b = tmp_path / "a", tmp_path / "b"
    store_a, store_b = proj_a / ".sldb", proj_b / ".sldb"
    runtime_cache._DOCS[(str(store_a), "d.md")] = object()
    runtime_cache._DOCS[(str(store_b), "d.md")] = object()
    built_cache._MEM[str(store_a)] = {}
    built_cache._MEM[str(store_b)] = {}
    semantic_doc_tags._DOC_TAGS[(str(proj_a / "d.md"), "h")] = ["t"]
    semantic_doc_tags._DOC_TAGS[(str(proj_b / "d.md"), "h")] = ["t"]
    api.forget_process_caches(store_a)
    assert all(k[0] != str(store_a) for k in runtime_cache._DOCS)
    assert str(store_b) in built_cache._MEM
    assert all("a/d.md" not in str(k) for k in semantic_doc_tags._DOC_TAGS)
    assert any(str(proj_b) in str(k) for k in semantic_doc_tags._DOC_TAGS)


def test_opening_many_synthetic_stores_stays_bounded(tmp_path):
    def fill(stores: int, docs_per_store: int) -> tuple[int, int]:
        api.forget_process_caches()
        for i in range(stores):
            store = str(tmp_path / f"s{i}" / ".sldb")
            runtime_cache._STORES[(store, "s")] = ((), [object()])
            for j in range(docs_per_store):
                runtime_cache._DOCS[(store, f"d{j}.md")] = object()
        per_store = max(
            (sum(1 for k in runtime_cache._DOCS if k[0] == str(tmp_path / f"s{i}" / ".sldb")) for i in range(stores)),
            default=0,
        )
        return len(runtime_cache._STORES), per_store

    cap, total = runtime_cache._DOCS.per_store, runtime_cache._DOCS.max_entries
    n_stores, per_store_n = fill(4, cap + 1000)
    assert n_stores == 4 and per_store_n <= cap
    four_n_stores, per_store_4n = fill(16, cap // 2)
    assert four_n_stores <= 8  # the cap, not 16: opening more stores evicted the oldest
    assert per_store_4n <= cap
    assert len(runtime_cache._DOCS) <= total


def test_a_store_with_thousands_of_documents_stays_cached_between_passes():
    """A desk of ~4000 documents: a second pass over it hits the cache. With a per-store bound
    below the store's size each pass evicted the previous one and re-extracted everything."""
    api.forget_process_caches()
    store, docs = "/stores/desk/.sldb", 4000
    for _ in range(2):
        for j in range(docs):
            if runtime_cache._DOCS.get((store, f"d{j}.md")) is None:
                runtime_cache._DOCS[(store, f"d{j}.md")] = object()
    assert sum(1 for k in runtime_cache._DOCS if k[0] == store) == docs


def test_unbounded_cache_decorator_is_gone():
    from sldb.stores.check_doc_anchors import _resolver

    assert _resolver.cache_info().maxsize is not None
