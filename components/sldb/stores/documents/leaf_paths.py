"""Every leaf of a payload as a dotted path (`a.b.0.c`), in order."""

from __future__ import annotations

from typing import Any


def leaf_paths(payload: dict[str, Any]) -> list[str]:
    """Every leaf address (dotted path) of a payload, shallow lists by index."""
    paths: list[str] = []
    _walk(payload, "", paths)
    return [path for path in paths if path]


def _walk(value: Any, prefix: str, paths: list[str]) -> None:
    if isinstance(value, dict):
        _walk_mapping(value, prefix, paths)
        return
    if isinstance(value, list):
        _walk_sequence(value, prefix, paths)
        return
    paths.append(prefix)


def _walk_mapping(value: dict[str, Any], prefix: str, paths: list[str]) -> None:
    if not value and prefix:
        paths.append(prefix)
        return
    for key, item in value.items():
        _walk(item, f"{prefix}.{key}" if prefix else key, paths)


def _walk_sequence(value: list[Any], prefix: str, paths: list[str]) -> None:
    if not value and prefix:
        paths.append(prefix)
        return
    for index, item in enumerate(value):
        _walk(item, f"{prefix}.{index}", paths)
