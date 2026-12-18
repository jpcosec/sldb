from __future__ import annotations

import logging
import shutil
import sys
from pathlib import Path

import pytest

import sldb.api as api
from sldb.store.io import index_db, invalidate_index_cache, load_semantic_dag, save_semantic_dag
from sldb.store.io.shards import delete_shard
from sldb.store.io.utils import yaml_dump, yaml_load
from sldb.store.layout import cache_dir, declared_semantic_dag_path, sections_shard_path, semantic_dag_path
from sldb.store.models.semantic_d_a_g import SemanticDAG
from sldb.store.models.semantic_node import SemanticNode
from sldb.store.section_rebuild import rebuild_sections_indexes

from sldb.store.semantic import RebuildReport, rebuild_semantic_indexes
from sldb.store.section_rebuild import _extract_sections


class TestExtractSectionsEdgeCases:
    def test_plain_paragraph_no_headings(self):
        md = "This is a plain paragraph with no headings.\n\nJust text."
        sections = _extract_sections(md)
        assert sections == []

    def test_empty_string(self):
        sections = _extract_sections("")
        assert sections == []

    def test_only_thematic_breaks_and_code_blocks(self):
        md = "---\n\n```python\nprint('hello')\n```\n\n***"
        sections = _extract_sections(md)
        assert sections == []

    def test_heading_with_no_map_attribute(self):
        md = "# Title\n\nSome content."
        sections = _extract_sections(md)
        assert len(sections) == 1
        assert sections[0]["title"] == "Title"
        assert sections[0]["line_start"] is not None

    def test_single_heading(self):
        md = "# Hello\n\nWorld"
        sections = _extract_sections(md)
        assert len(sections) == 1
        assert sections[0]["title"] == "Hello"
        assert sections[0]["level"] == 1
        assert sections[0]["slug"] == "hello"
        assert sections[0]["path"] == "hello"

    def test_multiple_headings_with_hierarchy(self):
        md = "# A\n\n## B\n\n### C\n\n# D"
        sections = _extract_sections(md)
        assert len(sections) == 4
        assert sections[0]["path"] == "a"
        assert sections[1]["path"] == "a/b"
        assert sections[2]["path"] == "a/b/c"
        assert sections[3]["path"] == "d"

    def test_malformed_heading_no_title(self):
        md = "# \n\nContent after empty heading."
        sections = _extract_sections(md)
        assert sections == []


class TestRebuildReportDataclass:
    def test_default_values(self):
        r = RebuildReport()
        assert r.docs_processed == 0
        assert r.docs_skipped_missing == 0
        assert r.docs_empty_sections == 0
        assert r.headings_no_map == 0
        assert r.verbose == []

    def test_increment_fields(self):
        r = RebuildReport()
        r.docs_processed += 1
        r.docs_skipped_missing += 2
        r.docs_empty_sections += 1
        r.headings_no_map += 1
        r.verbose.append("test message")
        assert r.docs_processed == 1
        assert r.docs_skipped_missing == 2
        assert r.docs_empty_sections == 1
        assert r.headings_no_map == 1
        assert r.verbose == ["test message"]


MISSING_MODULE = "sldb_sections_missing_models"
_MISSING_MODELS = '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class Note(StructuredNLDoc):
    __template__ = "# ⸢rev•title⸥\\n\\n## What\\n\\n⸢rev•what⸥\\n"
    title: str = Field(description="Title.")
    what: str = Field(description="What.")
'''


def test_missing_documents_log_one_summary_warning(tmp_path, monkeypatch, caplog):
    """Five tracked documents whose files are gone: one warning that says 5, not five lines."""
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "cache"))
    (tmp_path / f"{MISSING_MODULE}.py").write_text(_MISSING_MODELS, encoding="utf-8")
    sys.path.insert(0, str(tmp_path))
    try:
        root = tmp_path / "world"
        root.mkdir()
        sp = api.init_store(root).store_path
        api.add_model(sp, f"{MISSING_MODULE}:Note", str(tmp_path))
        for i in range(5):
            api.create_document(sp, "Note", root / "notes" / f"n{i}.md", {"title": f"n{i}", "what": "W."}, f"n{i}", str(tmp_path))
            (root / "notes" / f"n{i}.md").unlink()
        for i in range(5):  # the sections records live in the index, not the cache: drop them so the rebuild runs
            delete_shard(sections_shard_path(sp, "Note", f"n{i}"))
        shutil.rmtree(cache_dir(sp), ignore_errors=True)
        shutil.rmtree(tmp_path / "cache", ignore_errors=True)
        caplog.clear()
        with caplog.at_level(logging.WARNING, logger="sldb.store.section_sync"):
            report = rebuild_sections_indexes(sp, root, None, str(tmp_path))
        warnings = [r.getMessage() for r in caplog.records if r.name == "sldb.store.section_sync" and r.levelno == logging.WARNING]
        assert warnings == ["Sections rebuild: 5 documents missing on disk (Note: 5); e.g. notes/n0.md, notes/n1.md, notes/n2.md; `sldb stores prune-missing --apply` drops them from the store"]
        assert report.docs_skipped_missing == 5 and len(report.verbose) == 5
        assert sorted(report.missing_paths) == [f"notes/n{i}.md" for i in range(5)]
    finally:
        sys.path.remove(str(tmp_path))
        sys.modules.pop(MISSING_MODULE, None)


HAND_MODULE = "sldb_semantic_hand_declared_models"
_HAND_MODELS = '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class Spec(StructuredNLDoc):
    __semantics__ = {"type": ["knowledge", "spec"]}
    __template__ = "# ⸢rev•title⸥\\n"
    title: str = Field(description="Title.")


class Topology(StructuredNLDoc):
    __semantics__ = {"layer": ["topology"]}
    __template__ = "# ⸢rev•title⸥\\n"
    title: str = Field(description="Title.")
'''


def _hand_world(tmp_path):
    (tmp_path / f"{HAND_MODULE}.py").write_text(_HAND_MODELS, encoding="utf-8")
    sys.path.insert(0, str(tmp_path))
    root = tmp_path / "world"
    root.mkdir()
    store = api.init_store(root).store_path
    for model in ("Spec", "Topology"):
        api.add_model(store, f"{HAND_MODULE}:{model}", str(tmp_path))
    api.create_document(store, "Spec", root / "s1.md", {"title": "S1"}, "s1", str(tmp_path))
    api.create_document(store, "Topology", root / "t1.md", {"title": "T1"}, "t1", str(tmp_path))
    return store, root


def _parents_of(dag, tag):
    return next(n.parents for n in dag.nodes if n.id == tag)


def test_un_padre_declarado_a_mano_y_una_equivalencia_sobreviven_a_borrar_la_cache_y_el_indice(tmp_path):
    """The declarations live in `<store>/semantic_dag.yaml` (versioned), not only in the derived
    index: deleting `.sldb_cache/` and `.sldb/core/` — what a fresh clone lacks — and rebuilding
    keeps the hand-written parent and equivalence, with only the hand-written part in the file."""
    try:
        from sldb.stores.tags import semantic as sem  # deferred: importing the api here registers the
        store, root = _hand_world(tmp_path)  # index build, which must not precede other files' tests
        sem.add_semantic_parent(store, "layer.topology", "type.knowledge")
        sem.add_semantic_equivalence(store, "type.knowledge.spec", "global.spec")
        declared = declared_semantic_dag_path(store)
        assert declared.is_file() and cache_dir(store) not in declared.parents and store in declared.parents
        written = yaml_load(declared.read_text(encoding="utf-8"))
        assert written == {"parents": {"layer.topology": ["type.knowledge"]},
                           "equivalences": {"type.knowledge.spec": ["global.spec"]}}
        shutil.rmtree(cache_dir(store))
        shutil.rmtree(store / "core")
        invalidate_index_cache()
        from sldb.stores.open_store import open_store
        open_store(str(store))
        rebuild_semantic_indexes(store, root, api.resolve_model_ref, str(tmp_path))
        dag = load_semantic_dag(store)
        assert _parents_of(dag, "layer.topology") == ["layer", "type.knowledge"]
        assert dag.equivalences == {"type.knowledge.spec": ["global.spec"]}
    finally:
        sys.path.remove(str(tmp_path))
        sys.modules.pop(HAND_MODULE, None)


def test_las_declaraciones_previas_en_la_cache_y_en_el_indice_se_migran_al_archivo_versionado(tmp_path):
    """A store from before the declared file: its hand-written parents are in the old YAML under
    `.sldb_cache/` and in the SQLite row. The first load reads them once, writes the versioned
    file (only the hand-written part), and from then on they survive losing both old places."""
    store = tmp_path / ".sldb"
    (store / "core").mkdir(parents=True)
    derived = SemanticDAG(nodes=[SemanticNode(id=t, parents=p) for t, p in [
        ("type", []), ("type.knowledge", ["type"]), ("layer", []), ("layer.topology", ["layer"])]])
    save_semantic_dag(store, derived)
    assert not declared_semantic_dag_path(store).exists()
    legacy_cache = semantic_dag_path(store)
    legacy_cache.parent.mkdir(parents=True)
    legacy_cache.write_text(yaml_dump(SemanticDAG(
        nodes=[*derived.nodes[:3], SemanticNode(id="layer.topology", parents=["layer", "type.knowledge"])],
        equivalences={"type.knowledge.spec": ["global.spec"]}).model_dump()), encoding="utf-8")
    with_hand_in_index = SemanticDAG(
        nodes=[SemanticNode(id="layer", parents=["type"]), *derived.nodes[1:]],
        equivalences={})
    index_db.write(index_db.key_of(legacy_cache), with_hand_in_index.model_dump())
    invalidate_index_cache()
    dag = load_semantic_dag(store)
    assert _parents_of(dag, "layer.topology") == ["layer", "type.knowledge"]
    assert _parents_of(dag, "layer") == ["type"]
    assert dag.equivalences == {"type.knowledge.spec": ["global.spec"]}
    written = yaml_load(declared_semantic_dag_path(store).read_text(encoding="utf-8"))
    assert written["parents"] == {"layer": ["type"], "layer.topology": ["type.knowledge"]}
    shutil.rmtree(cache_dir(store))
    shutil.rmtree(store / "core")
    invalidate_index_cache()
    dag = load_semantic_dag(store)
    assert _parents_of(dag, "layer.topology") == ["type.knowledge"]  # only the declared parent is left: no rebuild re-derived "layer"
    assert dag.equivalences == {"type.knowledge.spec": ["global.spec"]}


SEMANTICS_MODULE = "sldb_semantic_grows_models"


def _semantics_source(extra: bool) -> str:
    semantics = '{"board": ["tareas"]}' if not extra else '{"board": ["tareas"], "domain": ["x"]}'
    return (
        "from pydantic import Field\n"
        "from sldb.models.structured_doc import StructuredNLDoc\n\n\n"
        "class Memo(StructuredNLDoc):\n"
        f"    __semantics__ = {semantics}\n"
        '    __template__ = "# \u2e22rev\u2022title\u2e25\\n\\nBody.\\n"\n'
        '    title: str = Field(description="Title.")\n'
    )


def _semantics_world(tmp_path):
    """A store with one Memo document indexed under `board.tareas`; returns (store, root, module file).

    The module's semantics then grow in the class file (no document text moves): the world the
    caller finishes by running the bulk operation under test."""
    from sldb.store.runtime_cache import invalidate_runtime_cache

    module = tmp_path / f"{SEMANTICS_MODULE}.py"
    module.write_text(_semantics_source(extra=False), encoding="utf-8")
    sys.path.insert(0, str(tmp_path))
    root = tmp_path / "world"
    root.mkdir()
    store = api.init_store(root).store_path
    api.add_model(store, f"{SEMANTICS_MODULE}:Memo", str(tmp_path))
    api.create_document(store, "Memo", root / "m.md", {"title": "m"}, "m", str(tmp_path))
    module.write_text(_semantics_source(extra=True), encoding="utf-8")
    sys.modules.pop(SEMANTICS_MODULE, None)
    invalidate_runtime_cache()
    invalidate_index_cache()
    return store, root


def _memo_tags(store, root) -> list[str]:
    from sldb.store.io.shard_compose import compose_documents_entries, compose_semantic_documents
    from sldb.store.layout import semantic_shard_path
    from sldb.store.io.shards import load_semantic_shard

    assert "domain.x" in load_named_semantics(store, root)
    assert "domain.x" in load_semantic_shard(semantic_shard_path(store, "Memo", "m")).tags
    assert "domain.x" in compose_semantic_documents(store)["m"].tags
    return next(e.semantic_tags for e in compose_documents_entries(store, "Memo") if e.name == "m")


def load_named_semantics(store, root) -> list[str]:
    from sldb.store.io import load_models_index, load_store_index

    entry = next(m for m in load_store_index(store).models if m.name == "Memo")
    return load_models_index(root / entry.models_index).semantics


@pytest.mark.parametrize("operation", ["reindex_model", "update_store_indexes"])
def test_una_semantica_nueva_en_el_modelo_reindexa_los_documentos_sin_untrack(tmp_path, operation):
    """`__semantics__` grew in the class while the documents' text stood still: the bulk
    operation discards the shards whose tags do not cover the new semantics, so the already
    tracked document carries the new tag — in the semantic shard, in its document entry and
    in the model's recorded semantics — without untracking it."""
    try:
        store, root = _semantics_world(tmp_path)
        assert "domain.x" not in load_named_semantics(store, root)
        if operation == "reindex_model":
            api.reindex_model(store, "Memo", str(tmp_path))
        else:
            api.update_store_indexes(store, str(tmp_path))
        assert "domain.x" in _memo_tags(store, root)
        assert api.check_store(store, root, str(tmp_path))["valid"]
    finally:
        sys.path.remove(str(tmp_path))
        sys.modules.pop(SEMANTICS_MODULE, None)
