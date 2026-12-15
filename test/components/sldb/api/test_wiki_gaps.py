"""Huecos vistos al construir una wiki sobre un store (nota 20261211-161416), uno por test.

(1) `models show` / `describe_model` expone docstring, `required`, el tipo completo por
campo, `__reference_models__` y los atributos de clase declarados; (2) el índice proyecta
dicts y listas de objetos; (3) una vista de proyección trae además un spec de componentes
renderizable construido desde su propia selección (con su `where`); (4) dos cuerpos
`rev,markdown` adyacentes sin un ancla entre ellos se rechazan al releer con esa
plantilla en vez de tragarse el segundo.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from pydantic import Field

from sldb.models.structured_doc import StructuredNLDoc
import sldb.api as api
from sldb.api import add_model, describe_model, evaluate_projection_view, init_store
from sldb.stores.documents.records import ast_for_target
from sldb.core.exceptions import SLDBASTError
from sldb.models.notation.diagram_specs.component import ComponentDiagram
from sldb.runtime.validation import extract_model_data, render_model_markdown
from sldb.store.edge_index.payload_projection import project_payload
from sldb.store.model_contract import projected_fields
from test_notation_view_and_routes import _create_sample_spec_and_nodes, test_store  # noqa: F401

RICH_MODULE = "sldb_wiki_gaps_models"
_RICH_SOURCE = '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class SubDoc(StructuredNLDoc):
    """Una pieza hija."""

    __template__ = "# \\u2981rev\\u2022title\\u2985"
    title: str = Field(description="Title.")


class RichDoc(StructuredNLDoc):
    """El documento rico de la wiki."""

    __reference_models__ = {"items": ["SubDoc"]}
    __workflow__ = {"states": ["open", "done"], "initial": "open"}
    __template__ = "# \\u2981rev\\u2022title\\u2985"
    title: str = Field(description="Title.")
    items: list[SubDoc] = Field(description="Child pieces.")
    mapping: dict[str, SubDoc] = Field(default_factory=dict, description="Pieces by name.")
    opt: str | None = Field(default=None, description="Optional note.")
'''


@pytest.fixture
def rich_store(tmp_path: Path):
    sys.modules.pop(RICH_MODULE, None)
    (tmp_path / f"{RICH_MODULE}.py").write_text(_RICH_SOURCE, encoding="utf-8")
    root = tmp_path / "repo"
    root.mkdir()
    init_store(root)
    add_model(root / ".sldb", f"{RICH_MODULE}:RichDoc", str(tmp_path))
    yield root / ".sldb", str(tmp_path)
    sys.modules.pop(RICH_MODULE, None)


def test_describe_model_exposes_docstring_required_full_types_and_class_attrs(rich_store):
    store, pythonpath = rich_store

    description = describe_model(store, "RichDoc", pythonpath)
    shown = ast_for_target(str(store), pythonpath, "models/RichDoc")["model"]

    assert description.model_dump() == shown
    assert description.docstring == "El documento rico de la wiki."
    fields = {f.name: f for f in description.fields}
    assert (fields["items"].annotation, fields["items"].required) == ("list[SubDoc]", True)
    assert (fields["mapping"].annotation, fields["mapping"].required) == ("dict[str, SubDoc]", False)
    assert (fields["opt"].annotation, fields["opt"].required) == ("str | None", False)
    assert description.reference_models == {"items": ["SubDoc"]}
    assert description.class_attributes["__reference_models__"] == {"items": ["SubDoc"]}
    assert description.class_attributes["__workflow__"] == {"states": ["open", "done"], "initial": "open"}


class NestedDoc(StructuredNLDoc):
    """A document with a dict field and a list-of-objects field."""

    __template__ = "# ⸢rev•title⸥"
    title: str = Field(description="Title.")
    meta: dict = Field(default_factory=dict, description="Free metadata.")
    steps: list[dict[str, str]] = Field(default_factory=list, description="Steps.")


def test_the_index_projection_keeps_dicts_and_lists_of_objects():
    payload = {"title": "a", "meta": {"k": "v"}, "steps": [{"name": "s1"}], "labels": ["x"]}

    assert project_payload(payload, None) == payload
    assert projected_fields(NestedDoc) == ["meta", "steps", "title"]


def test_a_projection_view_carries_a_renderable_spec_of_its_own_selection(test_store: Path):
    _create_sample_spec_and_nodes(test_store)
    view = {
        "name": "only_user",
        "title": "Only User",
        "nodes": [{"model": "SpecNodeDoc", "where": 'title = "User"'}],
        "relations": ["association"],
        "direction": "both",
    }

    result = evaluate_projection_view(test_store, view)

    spec = ComponentDiagram.model_validate(result["spec"])
    assert spec.id == "only_user"
    assert result["spec"]["data"]["nodes"] == {
        "document_SpecNodeDoc_spec1_User": {"label": "User", "kind": "SpecNodeDoc"}
    }
    assert result["spec"]["data"]["edges"] == []


class AdjacentBodyDoc(StructuredNLDoc):
    """The last `rev,markdown` section before a heading-less body: ambiguous on re-reading."""

    __template__ = "# ⸢rev•title⸥\n\n## Resumen\n\n⸢rev,markdown•summary⸥\n\n⸢rev,markdown•body⸥"
    title: str = Field(description="Title.")
    summary: str = Field(default="", description="Summary.")
    body: str = Field(default="", description="Body.")


class HeadedBodyDoc(StructuredNLDoc):
    """The same shape with a heading before the body: the heading is the boundary."""

    __template__ = "# ⸢rev•title⸥\n\n## Resumen\n\n⸢rev,markdown•summary⸥\n\n## Cuerpo\n\n⸢rev,markdown•body⸥"
    title: str = Field(description="Title.")
    summary: str = Field(default="", description="Summary.")
    body: str = Field(default="", description="Body.")


def test_adjacent_section_bodies_are_rejected_instead_of_swallowing_the_body():
    with pytest.raises(SLDBASTError, match="adjacent"):
        extract_model_data(AdjacentBodyDoc, "# T\n\n## Resumen\n\nSUMMARY\n\nBODY\n")


def test_a_heading_before_the_body_keeps_both_apart():
    payload = {"title": "T", "summary": "SUMMARY", "body": "BODY\n\nsecond para"}

    assert extract_model_data(HeadedBodyDoc, render_model_markdown(HeadedBodyDoc, payload)) == payload
