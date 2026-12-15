"""`code_root` in store.yaml: a store in a subfolder anchors code at the repository root.

Done condition of the task: the subfolder store, with `code_root` pointing at the root,
anchors a symbol of the root and its state is fresh (intact); text anchors stay
project-relative, and the default (no `code_root`) is unchanged.
"""
from __future__ import annotations

from pathlib import Path

import pytest

import sldb.api as api
from sldb.api.anchors import check_anchors, record_anchor, write_anchor
from sldb.api.stores.store_declaration import declaration_path, load_declaration, save_declaration
from sldb.cli import main as cli_main
from sldb.code.runtime import available
from sldb.models.anchor_state import AnchorState

pytestmark = pytest.mark.skipif(not available(), reason="tree-sitter runtime not installed (extra [code])")

CODE = 'def free(a):\n    """Free doc."""\n    return a\n'
REF = "code:src/x.py::free"


@pytest.fixture
def world(tmp_path):
    root = tmp_path / "repo"
    (root / "src").mkdir(parents=True)
    (root / "src" / "x.py").write_text(CODE, encoding="utf-8")
    sub = root / "docs" / "diseno"
    sub.mkdir(parents=True)
    (sub / "notes.md").write_text("# Notas\n\n## Beta\n\nDetalle beta.\n", encoding="utf-8")
    store = api.init_store(sub).store_path
    api.add_model(store, "sldb.models.code_anchor_doc:CodeAnchorDoc")
    declaration = load_declaration(store)
    declaration.code_root = "../.."  # relative to the project root (docs/diseno) -> repo root
    save_declaration(store, declaration)
    return root, sub, store


def test_without_code_root_the_subfolder_store_cannot_see_the_root_symbol(world):
    _root, sub, store = world
    declaration = load_declaration(store)
    declaration.code_root = None
    save_declaration(store, declaration)
    with pytest.raises(ValueError, match="no symbol 'free'"):
        record_anchor(sub, REF)  # project_root(store) is docs/diseno, not the repo root
    assert "code_root" not in declaration_path(store).read_text(encoding="utf-8")


def test_code_root_anchors_a_root_symbol_and_its_state_is_intact(world):
    root, sub, store = world
    assert declaration_path(store).read_text(encoding="utf-8").count("code_root: ../..") == 1
    assert cli_main(["anchors", "record", REF, "--write", "anchors/free.md", "--claim", "free at the root", "--store", str(store)]) == 0
    assert "ref: code:src/x.py::free" in (sub / "anchors" / "free.md").read_text(encoding="utf-8")
    [report] = check_anchors(store)
    assert (report.document, report.state) == ("free", AnchorState.INTACT)
    assert api.anchors_resolve(store, document="CodeAnchorDoc:free")["code"] == [
        {"path": "src/x.py", "symbol": "free", "via": "direct"}]
    assert api.anchors_resolve(store, target=REF)["documents"] == [{"doc": "CodeAnchorDoc:free", "via": "direct"}]


def test_code_root_moves_only_code_refs_not_text_refs(world):
    root, sub, store = world
    write_anchor(store, None, sub / "anchors" / "beta.md", record_anchor(sub, "notes.md#Beta"), "beta")
    write_anchor(store, None, sub / "anchors" / "free.md", record_anchor(root, REF), "free")
    states = {r.document: r.state for r in check_anchors(store)}
    assert states == {"beta": AnchorState.INTACT, "free": AnchorState.INTACT}


def test_declare_keeps_the_authored_code_root(world):
    from sldb.api.stores.declare_store import declare_store

    _root, sub, store = world
    assert declare_store(store, sub).code_root == "../.."
    found = next(p for p in Path(world[0]).rglob("store.yaml") if "diseno" in str(p))
    assert found == declaration_path(store)
