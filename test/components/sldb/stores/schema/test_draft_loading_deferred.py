"""`load_model_from_path` resolves deferred annotations of nested submodels.

A model with ``from __future__ import annotations`` whose submodel (in a sibling
module) itself references a later-defined class used to load as ``pkg.__draft__``
unregistered and fail schema generation with 'Outer is not fully defined', while
``stores check`` (real import) accepted it. The draft loader registers the module
and rebuilds the loaded class tree with each class's module namespace.
"""

from __future__ import annotations

from pathlib import Path

from sldb.stores.schema.model_drafts.draft_contract import validate_template_contract
from sldb.stores.schema.model_drafts.draft_loading import load_model_from_path


def test_draft_with_deferred_nested_submodel_is_fully_defined(tmp_path: Path) -> None:
    package = tmp_path / "pkg"
    package.mkdir()
    (package / "__init__.py").write_text("", encoding="utf-8")
    (package / "meta.py").write_text(
        "from __future__ import annotations\n"
        "from pydantic import BaseModel\n\n"
        "class Meta(BaseModel):\n"
        "    detail: Detail | None = None\n\n"
        "class Detail(BaseModel):\n"
        "    note: str = ''\n",
        encoding="utf-8",
    )
    (package / "models.py").write_text(
        "from __future__ import annotations\n"
        "from pydantic import Field\n"
        "from sldb.models.structured_doc import StructuredNLDoc\n"
        "from .meta import Meta\n\n"
        "class Outer(StructuredNLDoc):\n"
        "    __template__ = '# ⸢rev•title⸥\\n\\n⸢rev•meta⸥'\n"
        "    title: str = Field(description='Title')\n"
        "    meta: Meta | None = Field(default=None, description='Meta')\n",
        encoding="utf-8",
    )

    cls = load_model_from_path(package / "models.py", "pkg.models", "Outer", str(tmp_path))

    validate_template_contract(cls)
    assert {"Meta", "Detail"} <= set(cls.model_json_schema()["$defs"])
