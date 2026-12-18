"""Two projects, each with its own generated package (`sldb_generated`), read in one process:
each reference resolves to the class of the project asked for, not the first one imported."""

from __future__ import annotations

from sldb.stores.schema.model_registry.model_reference import resolve_model_ref

MODULE = '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class PieceDoc(StructuredNLDoc):
    __template__ = "# ⸢rev•title⸥"
    title: str = Field(description="Title.")
    {field}: str = Field(default="", description="Only in this project.")
'''


def _project(root, field):
    package = root / "sldb_generated"
    package.mkdir(parents=True)
    (package / "__init__.py").write_text("", encoding="utf-8")
    (package / "piece_doc.py").write_text(MODULE.format(field=field), encoding="utf-8")
    return str(root)


def test_each_project_resolves_its_own_generated_model(tmp_path):
    one, two = _project(tmp_path / "one", "colour"), _project(tmp_path / "two", "weight")
    first = resolve_model_ref("sldb_generated.piece_doc:PieceDoc", one)
    second = resolve_model_ref("sldb_generated.piece_doc:PieceDoc", two)
    assert "colour" in first.model_fields and "weight" in second.model_fields
    assert "colour" in resolve_model_ref("sldb_generated.piece_doc:PieceDoc", one).model_fields
