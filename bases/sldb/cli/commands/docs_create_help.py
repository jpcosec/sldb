"""`docs create --help` for a named model: the static parser help plus its fields, with defaults."""

from __future__ import annotations

import argparse
from typing import Any


def model_fields(opts: dict[str, str]) -> list[Any]:
    """Resolve `--model` in `--store` (with `--pythonpath`) to its field descriptions."""
    from sldb.stores.schema.model_registry.load_registered_model import load_registered_model
    from sldb.stores.schema.describe_field import describe_model_fields
    from sldb.stores.store_context import get_store_context

    store_path, _root = get_store_context(opts.get("--store"), mode="readonly")
    model_type = load_registered_model(store_path, opts["--model"], opts.get("--pythonpath")).model_type
    return describe_model_fields(model_type)


def print_create_help(opts: dict[str, str]) -> int:
    """Print the `docs create` help, listing `--model`'s fields when one is named."""
    create_parser().print_help()
    if opts.get("--model"):
        _print_field_lines(opts)
    return 0


def _print_field_lines(opts: dict[str, str]) -> None:
    try:
        fields = model_fields(opts)
    except Exception as exc:  # noqa: BLE001 - --help must not fail because the model does not resolve
        print(f"\nCould not list the fields of model '{opts['--model']}': {exc}")
        return
    print(f"\nFields of model '{opts['--model']}', usable as --<field> <value> flags:")
    for field in fields:
        print(_field_line(field))


def _field_line(field: Any) -> str:
    notes = "required" if field.required else f"default: {field.default!r}"
    if field.pattern:
        notes += f"; pattern: {field.pattern}"
    if field.enum:
        notes += f"; values: {field.enum}"
    return f"  --{field.name} <{field.kind}> [{notes}] {field.description}".rstrip()


def create_parser() -> argparse.ArgumentParser:
    """The `sldb docs create` subparser of a fresh top-level parser."""
    from sldb.cli.parser import build_parser

    node = build_parser()
    for step in ("docs", "create"):
        node = _child(node, step)
    return node


def _child(parser: argparse.ArgumentParser, name: str) -> argparse.ArgumentParser:
    for action in parser._actions:
        if isinstance(action, argparse._SubParsersAction) and name in action.choices:
            return action.choices[name]
    return parser
