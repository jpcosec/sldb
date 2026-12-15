"""La ruta de un documento tipado según el `__path_pattern__` de su modelo."""

from __future__ import annotations

from pathlib import Path
from typing import Any


def expand_path_pattern(model_name: str, pattern: str, name: str, payload: dict[str, Any] | None = None) -> str:
    """La ruta del patrón para un documento: `{name}`/`{id}` es su id sin el prefijo `Modelo/`,
    `{model}` el nombre del modelo y cada otro marcador un campo del payload."""
    values: dict[str, Any] = {**(payload or {}), "name": name.rsplit("/", 1)[-1], "model": model_name}
    values["id"] = values["name"]
    try:
        expanded = pattern.format_map(values)
    except KeyError as exc:
        raise ValueError(f"{model_name}.__path_pattern__ needs payload field {exc.args[0]!r}, which the document does not carry") from exc
    path = Path(expanded)
    if not expanded or path.is_absolute() or ".." in path.parts:
        raise ValueError(f"{model_name}.__path_pattern__ produced a path outside the project: {expanded!r}")
    return path.as_posix()
