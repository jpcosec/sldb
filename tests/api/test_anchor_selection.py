"""Resolver una selección (archivo y rango) al nodo que la contiene, y anclar por selección.

Sintéticos: una selección dentro de un método Python devuelve el método, su ref
``code:<ruta>::<qualified_name>`` y la cadena de contenedores; una selección dentro
de una sección Markdown devuelve la sección; anclar por selección guarda la cita
exacta (TextQuoteSelector) y, tras editar la función, regrabar deja el anclaje
intacto sobre el nodo nuevo.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

import sldb.api as api
from sldb.api.anchors import anchor_status, check_anchors, record_anchor, record_anchor_from_selection, resolve_selection, write_anchor
from sldb.api.anchors.anchor_docs import anchor_documents
from sldb.code.runtime import available
from sldb.models.anchor_state import AnchorState

pytestmark = pytest.mark.skipif(not available(), reason="tree-sitter runtime not installed (extra [code])")

CODE = 'class K:\n    """K doc."""\n\n    def m(self, x):\n        """M doc."""\n        return x + 1\n\n\ndef free(a):\n    """Free doc."""\n    return a\n'
MARKDOWN = "# Título\n\nIntro.\n\n## Alpha\n\nTexto alpha.\n\n### Beta\n\nDetalle beta aquí.\n\n## Gamma\n\nFin.\n"


@pytest.fixture
def world(tmp_path):
    root = tmp_path / "repo"
    (root / "src").mkdir(parents=True)
    (root / "docs").mkdir()
    (root / "src" / "x.py").write_text(CODE, encoding="utf-8")
    (root / "docs" / "page.md").write_text(MARKDOWN, encoding="utf-8")
    store = api.init_store(root).store_path
    api.add_model(store, "sldb.models.code_anchor_doc:CodeAnchorDoc")
    yield root, store
    for name in [m for m in sys.modules if m.startswith("tmpdocs")]:
        del sys.modules[name]


def _offset(text: str, needle: str) -> int:
    return text.index(needle)


def test_selection_inside_a_python_method_resolves_to_the_method_with_its_chain(world):
    root, _store = world
    start = _offset(CODE, "return x + 1")
    resolved = resolve_selection(root, "src/x.py", {"start_offset": start, "end_offset": start + len("return x + 1")})
    assert resolved["ref"] == "code:src/x.py::K.m"
    assert resolved["kind"] == "method" and resolved["type"] == "method"
    assert resolved["quote"] == "return x + 1"
    assert [c["ref"] for c in resolved["containers"]] == ["code:src/x.py::", "code:src/x.py::K"]
    assert resolved["span"]["start_line"] == 4 and resolved["span"]["end_line"] == 6
    assert resolved["selection"]["quote"] == "return x + 1"
    annotation = resolved["annotation"]
    assert annotation["target"]["type"] == "SpecificResource"
    assert annotation["target"]["source"] == "src/x.py"
    selectors = annotation["target"]["selector"]
    assert selectors[0]["type"] == "TextQuoteSelector" and selectors[0]["exact"] == "return x + 1"
    assert selectors[1]["type"] == "FragmentSelector" and selectors[1]["value"] == "line=6,6"


def test_selection_by_line_and_column_inside_a_function(world):
    root, _store = world
    resolved = resolve_selection(root, "src/x.py", {"start_line": 11, "start_column": 4, "end_line": 11, "end_column": 10})
    assert resolved["ref"] == "code:src/x.py::free"
    assert resolved["quote"] == "return"
    assert [c["kind"] for c in resolved["containers"]] == ["module"]


def test_selection_inside_a_markdown_section_resolves_to_the_section(world):
    root, _store = world
    resolved = resolve_selection(root, "docs/page.md", {"start_line": 11, "start_column": 0, "end_line": 11, "end_column": 7})
    assert resolved["ref"] == "docs/page.md#Beta"
    assert resolved["kind"] == "section" and resolved["type"] == "section"
    assert resolved["quote"] == "Detalle"
    assert [c["ref"] for c in resolved["containers"]] == ["docs/page.md#Título", "docs/page.md#Alpha"]


def test_anchoring_by_selection_keeps_the_quote_and_rerecording_after_edit_stays_intact(world):
    root, store = world
    start = _offset(CODE, "return x + 1")
    block = record_anchor_from_selection(root, "src/x.py", {"start_offset": start, "end_offset": start + 6})
    assert block["ref"] == "code:src/x.py::K.m"
    assert block["selection"]["quote"] == "return"
    assert block["annotation"]["target"]["selector"][0]["exact"] == "return"
    path = root / "anchors" / "m.md"
    write_anchor(store, None, path, block, "m adds one")
    [payload] = [d.payload for d in anchor_documents(store, None)]
    assert payload["selection"]["quote"] == "return"
    assert payload["annotation"]["target"]["selector"][0]["exact"] == "return"
    assert check_anchors(store)[0].state is AnchorState.INTACT
    source = root / "src" / "x.py"
    source.write_text(CODE.replace("return x + 1", "return x + 2"), encoding="utf-8")
    assert check_anchors(store)[0].state is AnchorState.CHANGED
    edited = source.read_text(encoding="utf-8")
    start2 = _offset(edited, "return x + 2")
    block2 = record_anchor_from_selection(root, "src/x.py", {"start_offset": start2, "end_offset": start2 + 12})
    write_anchor(store, None, path, block2, "m adds one")
    [report] = check_anchors(store)
    assert report.state is AnchorState.INTACT and report.ref == "code:src/x.py::K.m"
    [payload] = [d.payload for d in anchor_documents(store, None)]
    assert payload["selection"]["quote"] == "return x + 2"


def test_a_markdown_selection_anchors_its_section_intact_changed_and_lost(world):
    root, store = world
    block = record_anchor_from_selection(root, "docs/page.md", {"start_line": 11, "start_column": 0, "end_line": 11, "end_column": 7})
    assert block["ref"] == "docs/page.md#Beta"
    assert block["kind"] == "section"
    assert set(block["seen"]) == {"signature", "shape", "docstring", "body"}
    assert block["seen"]["docstring"] is None and block["seen"]["body"].startswith("sha256:")
    assert block["selection"]["quote"] == "Detalle"
    assert block["annotation"]["target"]["selector"][0]["exact"] == "Detalle"
    by_ref = record_anchor(root, "docs/page.md#Beta")
    assert by_ref == {key: block[key] for key in ("ref", "kind", "seen", "normalization", "recorded_with")}
    with pytest.raises(ValueError, match="no section 'Nope'"):
        record_anchor(root, "docs/page.md#Nope")
    path = root / "anchors" / "beta.md"
    write_anchor(store, None, path, block, "beta es el detalle")
    assert check_anchors(store)[0].state is AnchorState.INTACT
    assert anchor_status(block, MARKDOWN).state is AnchorState.INTACT
    page = root / "docs" / "page.md"
    page.write_text(MARKDOWN.replace("Detalle beta aquí.", "Otro detalle."), encoding="utf-8")
    [report] = check_anchors(store)
    assert report.state is AnchorState.CHANGED and report.changed == ["body"]
    assert anchor_status(block, page.read_text(encoding="utf-8")).state is AnchorState.CHANGED
    page.write_text(MARKDOWN.replace("### Beta\n\nDetalle beta aquí.\n\n", ""), encoding="utf-8")
    [report] = check_anchors(store)
    assert report.state is AnchorState.LOST and report.candidates == []
    assert anchor_status(block, page.read_text(encoding="utf-8")).state is AnchorState.LOST
    page.unlink()
    assert check_anchors(store)[0].state is AnchorState.LOST


def test_a_renamed_markdown_section_with_the_same_body_reconnects(world):
    root, store = world
    block = record_anchor_from_selection(root, "docs/page.md", {"start_line": 11, "end_line": 11})
    write_anchor(store, None, root / "anchors" / "beta.md", block, "beta es el detalle")
    (root / "docs" / "page.md").write_text(MARKDOWN.replace("### Beta", "### Beta dos"), encoding="utf-8")
    [report] = check_anchors(store)
    assert (report.state, report.to) == (AnchorState.RECONNECTED, "docs/page.md#Beta dos")
    [report] = check_anchors(store, record=True)
    assert report.state is AnchorState.RECONNECTED
    [report] = check_anchors(store)
    assert report.state is AnchorState.INTACT and report.ref == "docs/page.md#Beta dos"


def test_an_invalid_selection_is_refused(world):
    root, _store = world
    with pytest.raises(ValueError, match="outside|offset|line"):
        resolve_selection(root, "../x.py", {"start_offset": 0, "end_offset": 1})
    with pytest.raises(ValueError, match="outside|offset|line"):
        resolve_selection(root, "src/x.py", {"start_offset": 10_000, "end_offset": 10_001})
    with pytest.raises(ValueError, match="outside|offset|line"):
        resolve_selection(root, "src/x.py", {"start_offset": 5, "end_offset": 2})
