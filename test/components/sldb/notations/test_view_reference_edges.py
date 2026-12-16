"""La vista resuelta dibuja las aristas de campos de referencia (`__references__`) cuando la
notación declara un link para la relación `references`, igual que las de un RelationDoc.

El índice de aristas ya trae esa arista (origen de esquema, con el campo en su metadata); el
resolver de vistas solo cruzaba los RelationDoc, así que el link quedaba sin dibujar.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
import yaml

import sldb.api as api

MODULE = "sldb_view_ref_edge_models"
MODELS = '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class Target(StructuredNLDoc):
    __template__ = "# ⸢rev•title⸥"
    title: str = Field(description="Title.")


class Holder(StructuredNLDoc):
    __references__ = ["about"]
    __template__ = "---\\nabout: ⸢rev•about⸥\\n---\\n\\n# ⸢rev•title⸥"
    title: str = Field(description="Title.")
    about: str = Field(default="", description="Referenced document export id.")
'''


def _notation(link_relation: str) -> dict:
    return {
        "name": "refs-view",
        "title": "Refs view",
        "diagram_type": "component",
        "layout": {"kind": "graph"},
        "glyphs": [
            {"id": "holder", "model": "Holder", "shape": "box", "label": "{title}"},
            {"id": "target", "model": "Target", "shape": "box", "label": "{title}"},
        ],
        "links": [
            {"id": "about", "title": "About", "relation": link_relation, "draw": "line", "line": "dotted", "label": "about"},
        ],
    }


class World:
    def __init__(self, base: Path, link_relation: str = "references") -> None:
        self.root, self.py = base / "world", str(base)
        self.root.mkdir()
        self.store = api.init_store(self.root).store_path
        for model in ("Target", "Holder"):
            api.add_model(self.store, f"{MODULE}:{model}", self.py)
        api.init_relations(self.store, self.py)
        notation = base / "refs-view.yml"
        notation.write_text(yaml.safe_dump(_notation(link_relation)), encoding="utf-8")
        api.sync_notation(self.store, notation, self.py)
        self.doc("Target", "t1", {"title": "T1"})
        self.doc("Holder", "h1", {"title": "H1", "about": "Target:t1"})
        api.rebuild_edges(self.store, self.py)

    def doc(self, model: str, name: str, payload: dict) -> None:
        api.create_document(self.store, model, self.root / model.lower() / f"{name}.md", payload, name, self.py)

    def view(self) -> dict:
        return {
            "id": "refs",
            "name": "refs",
            "title": "Refs",
            "nodes": [{"model": "Holder"}, {"model": "Target"}],
            "relations": ["references"],
            "direction": "both",
            "notation": "NotationDoc:refs-view",
            "layout": {},
        }


@pytest.fixture
def world(tmp_path: Path) -> World:
    (tmp_path / f"{MODULE}.py").write_text(MODELS, encoding="utf-8")
    sys.path.insert(0, str(tmp_path))
    try:
        yield World(tmp_path)
    finally:
        sys.path.remove(str(tmp_path))
        sys.modules.pop(MODULE, None)


def _ref_edge(result: dict) -> dict:
    found = [
        e for e in result["edges"]
        if e["relation_type"] == "references"
        and e["source"].endswith("Holder/h1")
        and e["target"].endswith("Target/t1")
    ]
    assert len(found) == 1, result["edges"]
    return found[0]


def test_la_vista_resuelta_incluye_la_arista_del_campo_de_referencia_con_su_link(world: World) -> None:
    result = api.evaluate_projection_view(world.store, world.view(), pythonpath=world.py)
    edge = _ref_edge(result)
    [look] = [
        style for e, style in zip(result["edges"], result["notation"]["edges"], strict=True)
        if (e["source"], e["target"], e["relation_type"]) == (edge["source"], edge["target"], edge["relation_type"])
    ]
    assert look is not None, result["notation"]
    assert look["link"] == "LinkDoc:refs-view.about"
    assert look["line"] == "dotted"

    resolved = api.resolve_documents(world.store, "NotationDoc:refs-view", ["Holder:h1", "Target:t1"], pythonpath=world.py)
    assert [
        (link["source"], link["target"], link["relation"], link["link"], link["doc"])
        for link in resolved["links"]
    ] == [("Holder:h1", "Target:t1", "references", "LinkDoc:refs-view.about", None)]


def test_con_comodin_la_arista_de_referencia_recibe_el_estilo_del_link(tmp_path: Path) -> None:
    (tmp_path / f"{MODULE}.py").write_text(MODELS, encoding="utf-8")
    sys.path.insert(0, str(tmp_path))
    try:
        other = World(tmp_path, link_relation="*")
        result = api.evaluate_projection_view(other.store, other.view(), pythonpath=other.py)
    finally:
        sys.path.remove(str(tmp_path))
        sys.modules.pop(MODULE, None)
    edge = _ref_edge(result)
    [look] = [
        style for e, style in zip(result["edges"], result["notation"]["edges"], strict=True)
        if (e["source"], e["target"], e["relation_type"]) == (edge["source"], edge["target"], edge["relation_type"])
    ]
    assert look is not None, result["notation"]
    assert look["link"] == "LinkDoc:refs-view.about"
    assert look["line"] == "dotted"


def test_sin_link_para_references_la_arista_de_referencia_no_se_dibuja(tmp_path: Path) -> None:
    (tmp_path / f"{MODULE}.py").write_text(MODELS, encoding="utf-8")
    sys.path.insert(0, str(tmp_path))
    try:
        other = World(tmp_path, link_relation="unrelated")
    finally:
        sys.path.remove(str(tmp_path))
        sys.modules.pop(MODULE, None)
    resolved = api.resolve_documents(other.store, "NotationDoc:refs-view", ["Holder:h1", "Target:t1"], pythonpath=other.py)
    assert resolved["links"] == []
