"""The public anchor helpers (`sldb.anchors`): covering from the index, and one
anchor's state from payload + source text the caller already read - neither opens a
store document nor (for the state) anything at all.
"""
from __future__ import annotations

import builtins
import io
import sys

import pytest

import sldb.api as api
import sldb.anchors as anchors_api
from sldb.anchors import anchor_status, anchors_covering, parse_anchor_ref, payload_tags, parse_code_ref, record_anchor, tag_reach, write_anchor
from sldb.code.runtime import available
from sldb.core.exceptions import SLDBStoreError
from sldb.models.anchor_state import AnchorState

pytestmark = pytest.mark.skipif(not available(), reason="tree-sitter runtime not installed (extra [code])")

MODULE = "anchor_public_models"
MODELS = '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class Note(StructuredNLDoc):
    __template__ = "---\\ntags: ⸢optrev,list•tags⸥\\n---\\n\\n# ⸢rev•title⸥"
    title: str = Field(description="Title.")
    tags: list[str] = Field(default_factory=list, description="Pointers to categories.")
'''
CODE = 'class K:\n    """K doc."""\n\n    def m(self, x: int = 1) -> int:\n        """M doc."""\n        y = x + 1\n        return y\n'
REF = "code:src/x.py::K.m"
SOURCE = "src/x.py"


@pytest.fixture
def world(tmp_path):
    sys.modules.pop(MODULE, None)
    (tmp_path / f"{MODULE}.py").write_text(MODELS, encoding="utf-8")
    root, py = tmp_path / "repo", str(tmp_path)
    (root / "src").mkdir(parents=True)
    (root / "src" / "x.py").write_text(CODE, encoding="utf-8")
    store = api.init_store(root).store_path
    api.add_model(store, "sldb.models.code_anchor_doc:CodeAnchorDoc")
    api.add_model(store, f"{MODULE}:Note", py)
    block = {**record_anchor(root, REF), "tags": ["layer.interface.panel"]}
    write_anchor(store, py, root / "anchors" / "m.md", block, "m adds one", "m")
    api.create_document(store, "Note", root / "parent.md", {"title": "P", "tags": ["layer.interface"]}, "parent", py)
    api.create_document(store, "Note", root / "stray.md", {"title": "S", "tags": ["layer.other"]}, "stray", py)
    yield root, store, py, block
    sys.modules.pop(MODULE, None)


def _forbid_open(monkeypatch, suffix: str) -> None:
    real = builtins.open

    def guarded(file, *args, **kwargs):
        if str(file).endswith(suffix):
            raise AssertionError(f"opened {file} instead of reading the index / given text")
        return real(file, *args, **kwargs)

    monkeypatch.setattr(builtins, "open", guarded)
    monkeypatch.setattr(io, "open", guarded)


def test_the_names_are_public_in_anchors_and_in_the_api():
    for name in ("anchors_covering", "anchor_status", "payload_tags", "tag_reach", "parse_code_ref", "parse_anchor_ref"):
        assert name in anchors_api.__all__ and name in api.__all__
        assert getattr(anchors_api, name) is getattr(api, name)


def test_anchors_covering_reads_the_index_and_opens_no_document(world, monkeypatch):
    _root, store, _py, _block = world
    _forbid_open(monkeypatch, ".md")
    assert anchors_covering(store, "Note:parent") == [{"doc": "CodeAnchorDoc:m", "via": "tag:layer.interface", "ref": REF, "source": SOURCE}]
    assert anchors_covering(store, "CodeAnchorDoc:m") == [{"doc": "CodeAnchorDoc:m", "via": "direct", "ref": REF, "source": SOURCE}]
    assert anchors_covering(store, "Note:stray") == []
    with pytest.raises(SLDBStoreError):
        anchors_covering(store, "Note:nobody")
    with pytest.raises(SLDBStoreError):
        anchors_covering(store, "parent")


def test_anchor_status_from_the_given_text_reads_no_file(world, monkeypatch):
    _root, _store, _py, block = world
    payload = {k: block[k] for k in ("ref", "kind", "seen", "normalization")}
    _forbid_open(monkeypatch, ".py")
    assert anchor_status(payload, CODE).state is AnchorState.INTACT
    changed = anchor_status(payload, CODE.replace("return y", "return y + 1"))
    assert (changed.state, changed.changed) == (AnchorState.CHANGED, ["body"])
    renamed = anchor_status(payload, CODE.replace("def m(", "def renamed("))
    assert (renamed.state, renamed.to) == (AnchorState.RECONNECTED, "code:src/x.py::K.renamed")
    lost = anchor_status(payload, "def other():\n    return 0\n")
    assert (lost.state, lost.candidates) == (AnchorState.LOST, [])
    assert anchor_status({**payload, "ref": "nonsense"}, CODE).state is AnchorState.INVALID


def test_the_tag_helpers(world):
    _root, store, _py, _block = world
    assert payload_tags({"tags": [" a "], "semantic_tags": ["b"]}) == ["b", "a"]
    assert parse_code_ref(REF) == ("src/x.py", "K.m")
    assert parse_code_ref("src/x.py::K.m") is None
    reach = tag_reach(store, "layer.interface")
    assert {"layer.interface", "layer.interface.panel"} <= reach
    assert "layer.other" not in reach


def test_parse_anchor_ref_gives_the_source_and_node_of_code_and_text_refs():
    assert parse_anchor_ref("code:src/m.py::Box.area") == {"kind": "code", "source": "src/m.py", "node": "Box.area"}
    assert parse_anchor_ref("docs/page.md#Alpha") == {"kind": "text", "source": "docs/page.md", "node": "Alpha"}
    assert parse_anchor_ref("docs/page.md#node/AtomDoc:a1") == {"kind": "graph", "source": "docs/page.md", "node": "node/AtomDoc:a1"}
    assert parse_anchor_ref("docs/page.md#edge/e-1") == {"kind": "graph", "source": "docs/page.md", "node": "edge/e-1"}
    assert parse_anchor_ref("docs/page.md#node/") is None
    assert parse_anchor_ref("docs/page.md#node") == {"kind": "text", "source": "docs/page.md", "node": "node"}
    assert parse_anchor_ref("docs/page.md#") == {"kind": "text", "source": "docs/page.md", "node": ""}
    assert parse_anchor_ref("not a ref") is None
    assert parse_anchor_ref("/abs/page.md#Alpha") is None


def test_anchors_covering_gives_the_source_file_of_a_text_anchor(world):
    from sldb.anchors import record_anchor_from_selection

    root, store, py, _ = world
    (root / "docs").mkdir()
    (root / "docs" / "page.md").write_text("# Alpha\n\ncuerpo del texto\n", encoding="utf-8")
    block = record_anchor_from_selection(root, "docs/page.md", {"start_line": 3, "start_column": 0, "end_line": 3, "end_column": 6})
    assert block["ref"] == "docs/page.md#Alpha"
    write_anchor(store, py, root / "anchors" / "t.md", block, "t cites Alpha", "t")
    assert anchors_covering(store, "CodeAnchorDoc:t") == [{"doc": "CodeAnchorDoc:t", "via": "direct", "ref": "docs/page.md#Alpha", "source": "docs/page.md"}]
