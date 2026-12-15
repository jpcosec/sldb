"""Where `stores install-package` finds the declaration to install: a data file, a
`module:function` spec, or the name of an installed package (`sldb.stores.packages.discovery`)."""

from __future__ import annotations

import importlib
import json
from pathlib import Path
from typing import Any

import yaml

from sldb.stores.packages.discovery import normalize_plugin, package_by_name
from sldb.stores.packages.package_declaration import PackageDeclaration, as_declaration


def declaration_from_file(path: str | Path) -> PackageDeclaration:
    """A declaration written as data: a YAML or JSON file with the declaration's keys."""
    source = Path(path)
    text = source.read_text(encoding="utf-8")
    data = json.loads(text) if source.suffix == ".json" else yaml.safe_load(text)
    if not isinstance(data, dict):
        raise ValueError(f"{source} does not hold a package declaration mapping")
    return as_declaration(data, name=source.stem)


def declaration_from_spec(spec: str) -> PackageDeclaration:
    """The declaration a `module:function` (or `module:PLUGIN`) spec names directly."""
    attribute, loaded = _spec_attribute(spec)
    plugin = normalize_plugin(attribute, loaded)
    if plugin.declaration is None:
        raise ValueError(f"{spec!r} names no declaration")
    return plugin.declaration


def _spec_attribute(spec: str) -> tuple[str, Any]:
    """`(attribute, object)` a `module:attribute` spec names.

    Raises:
        ValueError: the spec is malformed or its module has no such attribute.
    """
    module_name, _, attribute = spec.partition(":")
    if not module_name or not attribute:
        raise ValueError(f"a package is written NAME, module:function or file.yaml, not {spec!r}")
    loaded = getattr(importlib.import_module(module_name), attribute, None)
    if loaded is None:
        raise ValueError(f"{spec!r}: {module_name} has no {attribute!r}")
    return attribute, loaded


def resolve_declaration(source: str) -> PackageDeclaration:
    """A package to install, by entry point name, `module:function` spec or data file.

    An existing file wins, then a spec (it carries `:`), then an installed package name."""
    if Path(source).is_file():
        return declaration_from_file(source)
    if ":" in source:
        return declaration_from_spec(source)
    package = package_by_name(source)
    if package.declaration is None:
        raise ValueError(f"sldb package {source!r} declares no declaration to install")
    return package.declaration
