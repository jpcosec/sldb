"""Import bindings keep their condition, and a later same-scope binding shadows them (spec 4.1)."""

from __future__ import annotations

from pathlib import Path

from sldb.selfdoc.python_source_graph import source_snapshot
from sldb.selfdoc.python_source_scan import scan_source_facts

SOURCE = '''from __future__ import annotations
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from other import Typed
try:
    import fast as engine
except ImportError:
    engine = None
from other import Shadowed


def Shadowed():
    pass


class Holder:
    value: Typed
    later: Shadowed
'''


def _graph(tmp_path: Path) -> dict:
    (tmp_path / "other.py").write_text("class Typed:\n    pass\n\n\nclass Shadowed:\n    pass\n", encoding="utf-8")
    (tmp_path / "m.py").write_text(SOURCE, encoding="utf-8")
    return {n["identity"]["node_id"]: n for n in source_snapshot(scan_source_facts(tmp_path, None), "demo")["nodes"]}


def test_each_import_keeps_the_condition_it_lives_under(tmp_path):
    imports = {e["metadata"]["local"]: e["metadata"] for e in _graph(tmp_path)["python:m"]["edges"] if e["relation_type"] == "imports"}
    assert imports["Typed"]["context"] == ["type_checking"]
    assert imports["engine"]["context"] == ["try"]
    assert "context" not in imports["TYPE_CHECKING"]


def test_a_later_definition_shadows_the_import_for_what_comes_after(tmp_path):
    nodes = _graph(tmp_path)
    imports = {e["metadata"]["local"]: e["metadata"] for e in nodes["python:m"]["edges"] if e["relation_type"] == "imports"}
    assert imports["Shadowed"]["shadowed_at"] == 12
    refs = {e["metadata"]["site"]: e["target_id"] for e in nodes["python:m:Holder"]["edges"] if e["relation_type"] == "references"}
    assert refs["value"] == "python:other:Typed"
    assert "later" not in refs  # `Shadowed` there is the local function, not the import


def _pkg(root: Path) -> dict:
    """A package whose `__init__` only re-exports (one explicit, one lazy by name map), a
    consumer, and an import nested inside a function."""
    (root / "data").mkdir(parents=True)
    (root / "data" / "__init__.py").write_text(
        '"""Package."""\nfrom data.store import SqlStore\n\n'
        '_LAZY = {"LazyThing": "data.store.LazyThing"}\n\n\n'
        'def __getattr__(name):\n    return _LAZY[name]\n', encoding="utf-8")
    (root / "data" / "store.py").write_text("class SqlStore:\n    pass\n\n\nclass LazyThing:\n    pass\n", encoding="utf-8")
    (root / "user.py").write_text(
        "from data import SqlStore, LazyThing\n\n\ndef f():\n    import data.store\n    return SqlStore\n", encoding="utf-8")
    return {n["identity"]["node_id"]: n for n in source_snapshot(scan_source_facts(root, None), "demo")["nodes"]}


def test_an_init_that_only_reexports_is_a_module_node_and_its_names_resolve(tmp_path):
    nodes = _pkg(tmp_path)
    assert nodes["python:data"]["identity"]["node_type"] == "python_module"  # no symbols of its own needed
    imports = {e["metadata"]["local"]: e["target_id"] for e in nodes["python:user"]["edges"] if e["relation_type"] == "imports"}
    assert imports["SqlStore"] == "python:data.store:SqlStore"    # explicit re-export chain
    assert imports["LazyThing"] == "python:data.store:LazyThing"  # lazy, by name map


def test_an_import_inside_a_function_is_an_edge_of_that_function(tmp_path):
    nodes = _pkg(tmp_path)
    nested = {(e["relation_type"], e["target_id"]) for e in nodes["python:user:f"]["edges"]}
    assert ("imports", "python:data.store") in nested


def test_python_scan_writes_the_graph_for_a_sibling_repo_without_tracking(tmp_path, capsys):
    import json

    from sldb.api import init_store
    from sldb.cli import main

    sibling = tmp_path / "sibling"  # its own store anchors source-root and graph-output
    sibling.mkdir()
    _pkg(sibling / "src")
    store = init_store(sibling).store_path
    argv = ["selfdoc", "python-scan", "--store", str(store), "--source-root", "src",
            "--system", "demo", "--graph-output", "out/source.graph.json"]
    assert main(argv) == 0
    printed = json.loads(capsys.readouterr().out)
    assert any(s["kind"] == "Module" and s["module"] == "data" for s in printed["symbols"])
    graph = json.loads((sibling / "out" / "source.graph.json").read_text(encoding="utf-8"))
    ids = {node["id"] for node in graph["nodes"]}
    assert {"python:data", "python:data.store:LazyThing", "python:data.store:SqlStore"} <= ids
    assert not (sibling / "knowledge").exists()  # scan wrote a graph and tracked no document


def test_check_reports_undeclared_unexplained_and_unresolved_apart(tmp_path):
    from sldb.selfdoc.python_source_scan import docstring_survey

    (tmp_path / "m.py").write_text('"""---\nid: m\n---\n"""\n\n\nclass A:\n    """Plain."""\n    x: Missing\n', encoding="utf-8")
    survey = docstring_survey(tmp_path)
    assert survey == {"undeclared": ["m.py:7"], "unexplained": ["m.py:1"]}
    metadata = source_snapshot(scan_source_facts(tmp_path, None), "demo")["metadata"]
    assert metadata["unresolved_references"] == ["m.py:9: Missing"]
