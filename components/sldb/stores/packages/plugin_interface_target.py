"""A qué archivo apunta lo que se lintea: una ruta o un módulo con nombre punteado.

La resolución no importa el módulo del plugin: busca el archivo en las rutas de
`sys.path`, así el chequeo por AST no ejecuta código ajeno.
"""

from __future__ import annotations

import sys
from pathlib import Path


def resolve_interface_path(target: str | Path) -> Path:
    """El archivo de la interfaz: una ruta a un `.py` (o a su carpeta) o un módulo punteado."""
    path = Path(target)
    if _is_file(path) or path.is_dir():
        return _in_directory(path) if path.is_dir() else path
    found = _find_in_sys_path(str(target))
    if found is None:
        raise FileNotFoundError(f"plugin interface not found: {target}")
    return found


def _is_file(path: Path) -> bool:
    return path.is_file()


def _in_directory(directory: Path) -> Path:
    for name in ("interface.py", "__init__.py"):
        if (directory / name).is_file():
            return directory / name
    raise FileNotFoundError(f"no interface.py in directory: {directory}")


def _find_in_sys_path(dotted: str) -> Path | None:
    parts = dotted.split(".")
    if any(not part.isidentifier() for part in parts):
        return None
    return next((found for entry in sys.path if (found := _find_in(entry, parts))), None)


def _find_in(entry: str, parts: list[str]) -> Path | None:
    base = Path(entry or ".")
    module = base.joinpath(*parts).with_suffix(".py")
    if module.is_file():
        return module
    package = base.joinpath(*parts)
    if package.is_dir() and ((package / "interface.py").is_file() or (package / "__init__.py").is_file()):
        return _in_directory(package)
    return None
