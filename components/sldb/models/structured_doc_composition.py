"""La composición de un documento tipado: qué texto dan sus refs y qué payload se lee de cada una."""

from __future__ import annotations

import copy
import os
from importlib import import_module
from pathlib import Path
from typing import Any
from sldb.ports.process_caches import register_process_cache
from sldb.ports.bounded_cache import BoundedCache

_EXTRACTED = register_process_cache("models.structured_doc_composition._EXTRACTED", BoundedCache(max_entries=2048), by_project_root=True)


def format_field_value(val: Any, payload: dict[str, Any], template: str) -> str:
    """El texto de un valor de campo compuesto, o el valor tal cual si la plantilla no se puede aplicar."""
    try: return template.format(**{"value": val, "val": val, **payload})
    except Exception: return str(val)


def wrap_field_piece(recorder: Any, text: str, res: dict[str, Any], idx: int, ref_str: str) -> str:
    """El texto de una pieza de campo envuelto por el recorder, con su fuente."""
    source = {"doc": res.get("doc"), "path": res.get("path") or ref_str, "model": res.get("model"), "field": res.get("field")}
    return recorder.wrap(text, {"piece": True, "source": source, "ref_index": idx, "ref": ref_str})


def wrap_document_piece(recorder: Any, text: str, model_name: str, idx: int, ref_str: str) -> str:
    """El texto de una pieza de documento envuelto por el recorder, con su fuente."""
    source = {"doc": None, "path": ref_str.strip("`"), "model": model_name, "field": None}
    return recorder.wrap(text, {"piece": True, "source": source, "ref_index": idx, "ref": ref_str})


def resolve_composition_model(value: Any):
    """El tipo de modelo de una composición: el tipo mismo, el que nombra `modulo:Clase`, o None."""
    if value is None or isinstance(value, type): return value
    if isinstance(value, str) and ":" in value:
        mod_name, _, attr_name = value.partition(":")
        obj: Any = import_module(mod_name)
        for attr in attr_name.split("."): obj = getattr(obj, attr)
        return obj
    return None


def extracted_composed_payload(model_type: Any, path: Path) -> dict[str, Any]:
    """El payload extraído de `path` como `model_type`, cacheado por (modelo, ruta, mtime, tamaño)."""
    from sldb.runtime.validation import extract_model_data

    with open(os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)), encoding="utf-8") as f:
        st = os.fstat(f.fileno())
        key = (model_type, str(path), st.st_mtime_ns, st.st_size)
        if (hit := _EXTRACTED.get(key)) is None:  # one operation renders the same refs several times
            hit = _EXTRACTED[key] = extract_model_data(model_type, f.read())
        return copy.deepcopy(hit)
