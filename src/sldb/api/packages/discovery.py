"""Discovering consumer packages by the `sldb.plugins` entry point group.

A distribution declares:

```toml
[project.entry-points."sldb.plugins"]
my_package = "my_package.plugin:PLUGIN"
```

`PLUGIN` is a dict (or an object with the same attributes); every key is optional but at
least one must be present:

- `declaration`: a `PackageDeclaration`, a dict of one, or a callable returning either —
  what `install_package` installs (also findable by name for `stores install-package`).
- `mcp_extension`: a callable `register(server, context)` for `sldb mcp`, the same shape
  `--extension module:function` loads. A bare callable loaded from the entry point also
  counts as one (the contribution is only its MCP tools).

Loading is fail-loud: a broken entry point raises naming it, like a bad `--extension`.
Actual discovery ties nothing to a concrete distribution, so tests pass fake entry points.
"""

from __future__ import annotations

import importlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Iterable

import yaml

from sldb.api.packages.package_declaration import PackageDeclaration, as_declaration

PLUGIN_GROUP = "sldb.plugins"
_MCP_KEYS = ("mcp_extension", "register_mcp", "register")
_DECLARATION_KEYS = ("declaration", "package_declaration")


@dataclass(frozen=True)
class DiscoveredPackage:
    """One `sldb.plugins` entry point, normalized: what it declares and what it registers."""

    name: str
    declaration: PackageDeclaration | None = None
    mcp_extension: Callable[..., Any] | None = None


def _from(value: Any, key: str) -> Any:
    """`key` out of a dict or an object/module, or None."""
    if isinstance(value, dict):
        return value.get(key)
    return getattr(value, key, None)


def normalize_plugin(name: str, loaded: Any) -> DiscoveredPackage:
    """The plugin an entry point loaded: a bare callable contributes MCP tools only."""
    if isinstance(loaded, PackageDeclaration):
        return DiscoveredPackage(name=name, declaration=loaded)
    holder = loaded
    for attr in ("PLUGIN", "SLDB_PLUGIN"):
        nested = _from(loaded, attr)
        if nested is not None and nested is not loaded:
            holder = nested
            break
    mcp = next((fn for key in _MCP_KEYS if callable(fn := _from(holder, key))), None)
    if mcp is None and callable(holder) and not isinstance(holder, dict):
        mcp = holder
    raw = next((value for key in _DECLARATION_KEYS if (value := _from(holder, key)) is not None), None)
    declaration = as_declaration(raw, name=name) if raw is not None else None
    if declaration is None and mcp is None:
        raise ValueError(f"sldb plugin {name!r} declares neither `declaration` nor `mcp_extension`")
    return DiscoveredPackage(name=name, declaration=declaration, mcp_extension=mcp)


def discover_packages(entry_points: Iterable[Any] | None = None) -> list[DiscoveredPackage]:
    """Every package the installed distributions declare, sorted by entry point name."""
    if entry_points is None:
        from importlib.metadata import entry_points as _entry_points

        entry_points = _entry_points(group=PLUGIN_GROUP)
    found = []
    for ep in entry_points:
        try:
            loaded = ep.load()
        except Exception as exc:
            raise ValueError(f"sldb plugin {ep.name!r} cannot be loaded ({ep}): {exc}") from exc
        found.append(normalize_plugin(ep.name, loaded))
    return sorted(found, key=lambda p: p.name)


def package_by_name(name: str, entry_points: Iterable[Any] | None = None) -> DiscoveredPackage:
    """The discovered package called `name`; the error lists the ones there are."""
    found = discover_packages(entry_points)
    for package in found:
        if package.name == name:
            return package
    known = ", ".join(p.name for p in found) or "(none)"
    raise ValueError(f"no sldb package {name!r} is installed; discovered: {known}")


def discover_mcp_extensions(entry_points: Iterable[Any] | None = None) -> list[Callable[..., Any]]:
    """The MCP extension of every discovered package that carries one, discovered order."""
    return [p.mcp_extension for p in discover_packages(entry_points) if p.mcp_extension is not None]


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
    module_name, _, attribute = spec.partition(":")
    if not module_name or not attribute:
        raise ValueError(f"a package is written NAME, module:function or file.yaml, not {spec!r}")
    module = importlib.import_module(module_name)
    loaded = getattr(module, attribute, None)
    if loaded is None:
        raise ValueError(f"{spec!r}: {module_name} has no {attribute!r}")
    plugin = normalize_plugin(attribute, loaded)
    if plugin.declaration is None:
        raise ValueError(f"{spec!r} names no declaration")
    return plugin.declaration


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
