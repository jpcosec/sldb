"""A document's edges are rebuilt when its model's contract moves, even if its text does not.

deskops added `__reference_models__` to TaskDoc and ran `stores update`: the models index took
the new contract, but every TaskDoc shard was reused (its document's hashes had not moved, and
no document was dirty), so the `depends_on` edges the declaration resolves never appeared and
`edges rebuild` walked nothing. Only deleting the shards by hand brought them.
"""

from __future__ import annotations

import sys

import sldb.api as api
from sldb.store.runtime_cache import invalidate_runtime_cache

MODULE = "sldb_edges_contract_test_models"
_MODELS = '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class Task(StructuredNLDoc):
    __references__ = ["depends_on"]
    {declaration}
    __template__ = "---\\ndepends_on: ⸢rev,list•depends_on⸥\\n---\\n\\n# ⸢rev•title⸥"
    title: str = Field(description="Title.")
    depends_on: list = Field(default_factory=list, description="Tasks this one waits for.")
'''


_TEXT_MODELS = '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class Pill(StructuredNLDoc):
    __template__ = "# ⸢rev•title⸥"
    title: str = Field(description="Title.")


class Task(StructuredNLDoc):
    __template__ = "# ⸢rev•title⸥"
    title: str = Field(description="Title.")
'''


def test_text_links_are_edges_of_the_index(tmp_path):
    """Decisión 2026-12-14 (opción A): cada enlace del texto es una arista derivada
    (`origin: "text"`): [[destino]] y [pred:: [[destino]]] son `references` (el
    predicado va en metadata), ![[doc]] es `composes`; lo que no resuelve se
    reporta en unresolved_references y el código no cuenta."""
    module, py = tmp_path / f"{MODULE}.py", str(tmp_path)
    module.write_text(_TEXT_MODELS, encoding="utf-8")
    sys.path.insert(0, py)
    try:
        root = tmp_path / "world"
        root.mkdir()
        sp = api.init_store(root).store_path
        api.add_model(sp, f"{MODULE}:Pill", py)
        api.add_model(sp, f"{MODULE}:Task", py)
        api.create_document(sp, "Task", root / "b.md", {"title": "b"}, "b", py)
        api.create_document(sp, "Task", root / "a.md", {"title": "a"}, "a", py)
        api.create_document(sp, "Pill", root / "pill-dup.md", {"title": "dup"}, "dup", py)
        api.create_document(sp, "Task", root / "task-dup.md", {"title": "dup"}, "dup", py)
        (root / "a.md").write_text(
            (root / "a.md").read_text(encoding="utf-8")
            + "\n\nVer [[b]] y [depends:: [[b]]] y ![[b]] y [[b#Detalle]] y [[dup]] y [[gone]].\n\n```\n[[codegone]]\n```\n",
            encoding="utf-8")
        api.update_store_indexes(sp, root, py)
        api.rebuild_edges(sp, py)

        references = [e for e in api.edges_from(sp, "Task:a", "references") if e.metadata.get("origin") == "text"]
        assert [e.target for e in references] == ["sldb://document/Task:b"] * 3
        by_kind = {e.metadata.get("kind"): e for e in references}
        assert by_kind["predicate_link"].metadata["predicate"] == "depends"
        assert "b" in {e.metadata["declared"] for e in references if e.metadata.get("kind") == "link"}
        anchored = [e for e in references if e.metadata.get("anchor") == "Detalle"]
        assert [e.target for e in anchored] == ["sldb://document/Task:b"]
        composes = [e for e in api.edges_from(sp, "Task:a", "composes") if e.metadata.get("origin") == "text"]
        assert [(e.target, e.metadata.get("kind")) for e in composes] == [("sldb://document/Task:b", "transclusion")]
        assert "Task:a" in {e.source[len("sldb://document/"):] for e in api.edges_to(sp, "Task:b", "references")}

        unresolved = {(u.target, u.reason, u.relation) for u in api.unresolved_references(sp)}
        assert ("gone", "missing_document", "references") in unresolved
        assert ("dup", "ambiguous", "references") in unresolved
        assert not [u for u in api.unresolved_references(sp) if "codegone" in u.target]
    finally:
        sys.path.remove(py)
        sys.modules.pop(MODULE, None)


def test_a_new_reference_declaration_reaches_the_edges_on_update(tmp_path):
    module, py = tmp_path / f"{MODULE}.py", str(tmp_path)
    module.write_text(_MODELS.format(declaration=""), encoding="utf-8")
    sys.path.insert(0, py)
    try:
        root = tmp_path / "world"
        root.mkdir()
        sp = api.init_store(root).store_path
        api.add_model(sp, f"{MODULE}:Task", py)
        api.create_document(sp, "Task", root / "b.md", {"title": "b"}, "b", py)
        api.create_document(sp, "Task", root / "a.md", {"title": "a", "depends_on": ["b"]}, "a", py)
        assert api.edges_from(sp, "Task:a", "references") == []        # a bare id in a free field

        module.write_text(_MODELS.format(declaration='__reference_models__ = {"depends_on": ["Task"]}'), encoding="utf-8")
        sys.modules.pop(MODULE, None)
        invalidate_runtime_cache()
        api.update_store_indexes(sp, root, py)
        assert [e.target for e in api.edges_from(sp, "Task:a", "references")] == ["sldb://document/Task:b"]
        assert api.rebuild_edges(sp, py).docs_written == 0, "and the next rebuild has nothing left to do"
    finally:
        sys.path.remove(py)
        sys.modules.pop(MODULE, None)
