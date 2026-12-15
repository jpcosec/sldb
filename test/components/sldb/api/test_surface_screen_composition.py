"""Un paquete sintético siembra una composición de pantalla como documento del store, con el
formato que lee surface (`surface/src/core/screen-composition.ts`): categorías con sus
diagramas y los paneles `diagram`/`source`, el de texto ligado al nodo seleccionado. La
montada en editores la prueba `ScreenCompositionView.test.tsx` con este mismo payload.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

import sldb.api as api

MODULE = "sldb_surface_composition_test_models"
MODELS_SOURCE = '''from pydantic import BaseModel, Field
from sldb.models.structured_doc import StructuredNLDoc


class Panel(BaseModel):
    view: str = Field(description="Vista de surface que monta el panel.")
    binds_to: str = Field(default="", description="A qué se liga el panel en la pantalla.")


class Diagram(BaseModel):
    id: str = Field(description="Id del diagrama en la categoría.")
    title: str = Field(default="", description="Título del diagrama.")
    diagram_type: str = Field(default="", description="Tipo de diagrama.")


class Category(BaseModel):
    name: str = Field(description="Nombre de la categoría.")
    diagrams: list[Diagram] = Field(description="Diagramas de la categoría, en orden.")


class ScreenDoc(StructuredNLDoc):
    __template__ = """---
categories: ⸢rev•categories⸥
graph_editor: ⸢rev•graph_editor⸥
text_editor: ⸢rev•text_editor⸥
---

# ⸢rev•title⸥

## Description

⸢rev,markdown•description⸥
""".strip()
    title: str = Field(description="Título de la pantalla.")
    categories: list[Category] = Field(description="Categorías con sus diagramas, en orden.")
    graph_editor: Panel = Field(description="Panel del editor de grafo.")
    text_editor: Panel = Field(description="Panel del editor de texto.")
    description: str = Field(default="", description="Descripción de la pantalla.")
'''

PAYLOAD = {
    "title": "Catálogo sintético",
    "categories": [
        {
            "name": "Flujos",
            "diagrams": [
                {"id": "spec-flujo", "title": "Flujo principal", "diagram_type": "activity"},
                {"id": "spec-revision", "title": "Revisión", "diagram_type": "activity"},
            ],
        }
    ],
    "graph_editor": {"view": "diagram", "binds_to": "selected_diagram"},
    "text_editor": {"view": "source", "binds_to": "selected_node"},
    "description": "Pantalla sintética de prueba.",
}


@pytest.fixture
def project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    root = tmp_path / "repo"
    root.mkdir()
    (root / f"{MODULE}.py").write_text(MODELS_SOURCE, encoding="utf-8")
    monkeypatch.syspath_prepend(str(root))
    yield root
    sys.modules.pop(MODULE, None)


def declaration() -> api.PackageDeclaration:
    return api.PackageDeclaration.model_validate(
        {
            "name": "demo_surface_pkg",
            "models": [f"{MODULE}:ScreenDoc"],
            "seeds": [
                {
                    "path": "screens/catalog.md",
                    "mode": "managed",
                    "document": {"model": "ScreenDoc", "name": "catalog", "payload": PAYLOAD},
                    "track": True,
                }
            ],
        }
    )


def test_synthetic_package_seeds_a_screen_composition_document(project: Path) -> None:
    report = api.install_package(project, declaration())
    assert report.applied and "screens/catalog.md" in report.seeds_added
    store = project / ".sldb"
    rows = api.select_documents(store, {"model": "ScreenDoc"})
    assert [row["name"] for row in rows] == ["catalog"]
    payload = api.serialize_document(api.runtime_document(store, None, "ScreenDoc/catalog"))["payload"]
    # El payload sembrado es, campo a campo, el formato que el compositor de surface lee.
    assert payload["title"] == PAYLOAD["title"]
    assert payload["categories"] == PAYLOAD["categories"]
    assert payload["graph_editor"] == PAYLOAD["graph_editor"]
    assert payload["text_editor"] == PAYLOAD["text_editor"]
    assert (project / "screens/catalog.md").is_file()
