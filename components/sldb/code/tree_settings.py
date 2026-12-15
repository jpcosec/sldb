"""Los strings literales que los `settings.py` de un árbol declaran, con caché por árbol."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.code.files import find_files
from sldb.code.py_statement_bindings import settings_literals
from sldb.code.runtime import parse
from sldb.ports.process_caches import register_process_cache
from sldb.ports.bounded_cache import BoundedCache

_SETTINGS_CACHE = register_process_cache("code.tree_settings._SETTINGS_CACHE", BoundedCache(max_entries=64))


def _fingerprint(root: Path, rels: list[str]) -> tuple[Any, ...]:
    """La huella de los `settings.py` de `rels`: ruta, mtime y tamaño de cada uno (None si no se puede leer)."""
    out = []
    for r in rels:
        try:
            st = (root / r).stat()
            out.append((r, st.st_mtime_ns, st.st_size))
        except OSError:
            out.append((r, None, None))
    return tuple(out)


def _read_settings(root: Path, rels: list[str]) -> dict[str, str]:
    """Los literales de cada `settings.py` de `rels`, en el orden de `find_files`; el último gana."""
    out: dict[str, str] = {}
    for r in rels:
        try:
            data = (root / r).read_bytes()
        except OSError:
            continue
        out.update(settings_literals(parse(data).root_node, data))
    return out


def tree_settings(root: Path) -> dict[str, str]:
    """Literal strings assigned at the top level of every `settings.py` under `root`, in `find_files` order.

    Cached per root by the fingerprint (path, mtime, size) of the `settings.py` files found, so a tree scan
    parses each one once and re-walks the tree only when one of them changed.
    """
    cached = _SETTINGS_CACHE.get(str(root))
    if cached is not None and _fingerprint(root, [r for r, _m, _s in cached[0]]) == cached[0]:
        return dict(cached[1])
    rels = [r for r in find_files(root) if Path(r).name == "settings.py"]
    out = _read_settings(root, rels)
    _SETTINGS_CACHE[str(root)] = (_fingerprint(root, rels), out)
    return dict(out)
