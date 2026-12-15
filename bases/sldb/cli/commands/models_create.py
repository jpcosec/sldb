"""`sldb models create`: CLI adapter over `sldb.api.render_model_module` (the generator
`sldb.api.create_model` uses); writes the module to `--output` or prints it, and registers
nothing (`sldb models add` does)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml

from sldb.stores.schema.model_create.model_declaration import ModelDeclaration
from sldb.stores.schema.model_create.model_generation import render_model_module
from sldb.cli.utils import write_text

#: Options that may also come from the fields spec; the CLI option wins.
_ATTRIBUTES = ("family", "authority", "semantics", "containment", "references", "compositions")
#: Options taken as plain text; the others parse as JSON or YAML.
_PLAIN = ("family", "authority")


class ModelsCreateCLI:
    def create(self, args: Any) -> int:
        spec, fields = _field_spec(args)
        content = render_model_module(_declaration(args, spec, fields), getattr(args, "store", None), getattr(args, "pythonpath", None))
        return _emit(args, content)


def _field_spec(args: Any) -> tuple[dict[str, Any], list]:
    spec = yaml.safe_load(Path(args.fields).read_text(encoding="utf-8")) or {}
    fields = spec.get("fields", spec if isinstance(spec, list) else [])
    if not isinstance(fields, list) or not fields:
        raise SystemExit("Field spec must define a non-empty 'fields' list.")
    return (spec if isinstance(spec, dict) else {}), fields


def _declaration(args: Any, spec: dict[str, Any], fields: list) -> ModelDeclaration:
    base = spec.get("base")
    return ModelDeclaration(
        name=spec.get("name", args.name), fields=fields, template=Path(args.template).read_text(encoding="utf-8"),
        base=None if base in (None, "StructuredNLDoc") else base, **{name: _value(name, spec, args) for name in _ATTRIBUTES})


def _emit(args: Any, content: str) -> int:
    if args.stdout:
        print(content, end="")
        return 0
    write_text(args.output, content)
    print(f"Wrote {args.output}")
    return 0


def _value(name: str, spec: dict[str, Any], args: Any) -> Any:
    value = getattr(args, name, None)
    if value is None:
        return spec.get(name)
    if not isinstance(value, str) or name in _PLAIN:
        return value
    return json.loads(value) if value.startswith(("{", "[")) else yaml.safe_load(value)
