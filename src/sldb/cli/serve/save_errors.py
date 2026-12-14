"""Rejections of the HTTP `/save` contract: a change's shape, a stale guard, a taken target."""

from __future__ import annotations

from pathlib import Path
from typing import Any


def bad(message: str, status: int = 400) -> tuple[dict[str, Any], int]:
    return {"ok": False, "error": message}, status


def pointed(path: Path, name: str) -> tuple[Path | None, tuple[dict[str, Any], int] | None]:
    """A create's chosen file must not exist yet."""
    if path.exists():
        return None, bad(f"El archivo de {name} ya existe; elige otro ID.", 409)
    return path, None


def payload_error(change: dict[str, Any], name: str) -> tuple[dict[str, Any], int] | None:
    if not isinstance(change.get("payload"), dict):
        return bad(f"Contenido inválido: {name}.")
    return None


def track_error(change: dict[str, Any], name: str, existing: Any, project_root: Path) -> tuple[dict[str, Any], int] | None:
    """What a `track` change must pass: a new name and an existing file to track."""
    if existing is not None:
        return bad(f"Ya existe el documento {name}.", 409)
    if not isinstance(change.get("path"), str):
        return bad(f"Ruta inválida: {name}.")
    if not (project_root / change["path"]).is_file():
        return bad(f"No existe el archivo {change['path']}.", 404)
    return None


def tracked_error(change: dict[str, Any], name: str, action: str, existing: Any) -> tuple[dict[str, Any], int] | None:
    """What an update/delete/move/untrack must pass: current document, matching guard, shape."""
    if existing is None or _stale(change, action, existing):
        return bad(f"{name} cambió en SLDB. Recarga para evitar sobrescribirlo.", 409)
    if action == "update" and change.get("model") != existing.model_name:
        return bad("No se puede cambiar la clase de un documento existente.")
    if action == "update":
        return payload_error(change, name)
    if action == "move" and not isinstance(change.get("path"), str):
        return bad(f"Ruta inválida: {name}.")
    return None


def _stale(change: dict[str, Any], action: str, existing: Any) -> bool:
    """`expected` (when sent) must match the current payload; an update or delete needs some
    guard, `expected` or `expected_source_hash` (the latter is checked by `apply_batch`)."""
    if "expected" in change:
        return existing.payload != change["expected"]
    return action in ("update", "delete") and "expected_source_hash" not in change
