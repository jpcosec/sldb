"""Generate a model module from its declaration: base resolution, rendering, check, write."""

from __future__ import annotations

from pathlib import Path

from sldb.api.model_create.model_check import ModelCheck
from sldb.api.model_create.model_declaration import ModelDeclaration
from sldb.api.model_create.model_source import ModelSource
from sldb.api.model_create.module_writing import write_module
from sldb.api.model_registry.load_registered_model import load_registered_model
from sldb.core.exceptions import SLDBModelError


def generate_model(sp: Path, declaration: ModelDeclaration, package: str, pythonpath: str) -> tuple[Path, str, ModelSource]:
    """Resolve the base, render and check the module, write it; return its path, ref and source."""
    d = declaration
    base_ref, head, inherited_fields = resolve_base(sp, d.base, pythonpath)
    source = ModelSource.of(d.name, d.fields, d.template, base_ref, inherited_fields=inherited_fields, **d.attributes())
    module_text = source.module(head)
    _require_working(module_text, d.name)
    path = write_module(source, package, pythonpath, module_text)
    return path, f"{package}.{source.snake}:{d.name}", source


def _require_working(module_text: str, name: str) -> None:
    """Refuse a generated module that does not import and roundtrip."""
    check = ModelCheck(module_text, name)()
    if not check["ok"]:
        raise SLDBModelError(f"The generated model {name} does not work: {'; '.join(check['errors'])}")


def resolve_base(sp: Path, base: str | None, pythonpath: str) -> tuple[tuple[str, str], str | None, set[str]]:
    """The base's (module, class), the head of its template and the field names it brings."""
    if base is None:
        return ("sldb", "StructuredNLDoc"), None, set()
    cls = load_registered_model(sp, base, pythonpath).model_type
    head = str(getattr(cls, "__template__", "")).strip() or None
    return (cls.__module__, cls.__name__), head, set(cls.model_fields.keys())
