"""Writing a static site export, retiring the pages of a previous export."""

from __future__ import annotations

import json
from pathlib import Path


def _previous_files(out: Path) -> list[str]:
    manifest = out / "manifest.json"
    if not manifest.is_file():
        return []
    try:
        return json.loads(manifest.read_text(encoding="utf-8"))["files"]
    except (OSError, ValueError, KeyError, TypeError):
        return []


def _remove_if_stale(out: Path, root: Path, relative: str, generated: set[str]) -> None:
    if relative in generated or relative == "manifest.json":
        return
    target = (out / str(relative)).resolve()
    if target.is_relative_to(root) and target.suffix in (".html", ".json") and target.is_file():
        target.unlink()


def write_site(out: Path, files: dict[str, str]) -> None:
    """Remove stale pages of the previous export, then write every generated file."""
    for relative in _previous_files(out):
        _remove_if_stale(out, out.resolve(), relative, set(files))
    out.mkdir(parents=True, exist_ok=True)
    for relative, content in files.items():
        (out / relative).write_text(content, encoding="utf-8")
