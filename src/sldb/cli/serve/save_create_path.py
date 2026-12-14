"""Where a newly created document goes: its model's `__path_pattern__`, an explicit `path`,
or the historical default beside the model's documents."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.cli.serve.save_errors import bad


def create_path(change: dict[str, Any], name: str, model_type: Any, model_name: str, docs: list[Any], project_root: Path) -> tuple[Path | None, tuple[dict[str, Any], int] | None]:
    """An explicit `path` must be exactly what the pattern produces when the model declares one."""
    pattern = str(getattr(model_type, "__path_pattern__", "") or "")
    supplied = change.get("path")
    if pattern and (patterned := _pattern_path(change, name, model_type, model_name, supplied, project_root)) is not None:
        return patterned
    if supplied is not None:
        return _supplied_path(supplied, name, project_root)
    return default_document_path(model_name, name, docs, project_root), None


def _pattern_path(change: dict[str, Any], name: str, model_type: Any, model_name: str, supplied: Any, project_root: Path) -> tuple[Path | None, tuple[dict[str, Any], int] | None] | None:
    """The path a model's `__path_pattern__` produces for this create; `None` without a pattern."""
    if not str(getattr(model_type, "__path_pattern__", "") or ""):
        return None
    try:
        expected = model_type.expanded_path(name, change.get("payload"))
    except (ValueError, AttributeError, IndexError, KeyError) as exc:
        return None, bad(str(exc))
    if supplied is not None and _relative(supplied, project_root) != expected:
        return None, bad(f"La ruta de {name} debe ser {expected} según el __path_pattern__ de {model_name}: {supplied!r}.")
    return project_root / expected, None


def _supplied_path(supplied: Any, name: str, project_root: Path) -> tuple[Path | None, tuple[dict[str, Any], int] | None]:
    if not isinstance(supplied, str) or not supplied:
        return None, bad(f"Ruta inválida: {name}.")
    raw = Path(supplied)
    return (raw if raw.is_absolute() else project_root / raw), None


def _relative(supplied: Any, project_root: Path) -> str | None:
    if not isinstance(supplied, str) or not supplied:
        return None
    raw = Path(supplied)
    resolved = (raw if raw.is_absolute() else project_root / raw).resolve()
    try:
        return resolved.relative_to(project_root.resolve()).as_posix()
    except ValueError:
        return None


def default_document_path(model_name: str, name: str, docs: list[Any], root: Path) -> Path:
    existing = next((d for d in docs if d.model_name == model_name), None)
    directory = root / Path(existing.path).parent if existing is not None else root / model_name
    return directory / f"{name}.md"
