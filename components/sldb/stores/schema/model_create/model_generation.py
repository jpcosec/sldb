"""Generate a model module from its declaration: base resolution, rendering, check, write."""

from __future__ import annotations

from pathlib import Path

from sldb.stores.schema.model_create.model_check import ModelCheck
from sldb.stores.schema.model_create.model_declaration import ModelDeclaration
from sldb.stores.schema.model_create.model_source import ModelSource
from sldb.stores.schema.model_create.module_writing import write_module
from sldb.stores.schema.model_registry.load_registered_model import load_registered_model
from sldb.stores.schema.model_registry.model_reference import resolve_model_ref
from sldb.stores.open_store import open_store
from sldb.core.exceptions import SLDBModelError


def render_model_module(declaration: ModelDeclaration, store: str | Path | None = None, pythonpath: str | None = None) -> str:
    """The module `declaration` makes, checked to import and round-trip, and written nowhere.

    Only a `base` needs the store, where that model is registered (`store` names it, or the
    nearest one is used). SLDBModelError when the declaration or the module does not work.
    """
    sp = open_store(store, mode="readonly").store_path if declaration.base else None
    return _source(sp, declaration, pythonpath or ".")[0]


def generate_model(sp: Path, declaration: ModelDeclaration, package: str, pythonpath: str) -> tuple[Path, str, ModelSource]:
    """Render and check the module, write it; return its path, ref and source."""
    module_text, source = _source(sp, declaration, pythonpath)
    path = write_module(source, package, pythonpath, module_text)
    return path, f"{package}.{source.snake}:{declaration.name}", source


def _source(sp: Path | None, declaration: ModelDeclaration, pythonpath: str) -> tuple[str, ModelSource]:
    d = declaration
    base_ref, head, inherited_fields = resolve_base(sp, d.base, pythonpath)
    source = ModelSource.of(d.name, d.fields, d.template, base_ref, inherited_fields=inherited_fields, **d.attributes())
    module_text = source.module(head)
    _require_working(module_text, d.name, d.example)
    return module_text, source


def _require_working(module_text: str, name: str, example: dict | None = None) -> None:
    """Refuse a generated module that does not import and roundtrip."""
    check = ModelCheck(module_text, name, example)()
    if not check["ok"]:
        raise SLDBModelError(f"The generated model {name} does not work: {'; '.join(check['errors'])}")


def resolve_base(sp: Path, base: str | None, pythonpath: str) -> tuple[tuple[str, str], str | None, set[str]]:
    """The base's (module, class), the head of its template and the field names it brings."""
    if base is None:
        return ("sldb.models.structured_doc", "StructuredNLDoc"), None, set()
    cls = resolve_model_ref(base, pythonpath) if ":" in base else load_registered_model(sp, base, pythonpath).model_type
    head = str(getattr(cls, "__template__", "")).strip() or None
    return (cls.__module__, cls.__name__), head, set(cls.model_fields.keys())
