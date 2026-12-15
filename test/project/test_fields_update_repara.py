"""`fields update` valida el resultado de la escritura, no el estado previo: puede
escribir el campo que falta en un documento hoy inválido si con eso queda válido, y
sigue rechazando lo que no deja el documento válido."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

import sldb.api as api
from sldb.cli import main as cli_main
from sldb.store.runtime_cache import invalidate_runtime_cache

MODULE = "sldb_fields_update_repara_models"

MODELS = '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class Nota(StructuredNLDoc):
    __template__ = """---
nombre: ⸢rev•nombre⸥
---

# ⸢rev•title⸥
"""
    title: str = Field(description="Title.")
    nombre: str = Field(description="Name.")
'''


@pytest.fixture
def store(tmp_path: Path):
    py = str(tmp_path)
    (tmp_path / f"{MODULE}.py").write_text(MODELS, encoding="utf-8")
    sys.modules.pop(MODULE, None)
    invalidate_runtime_cache()
    sys.path.insert(0, py)
    root = tmp_path / "repo"
    root.mkdir()
    sp = api.init_store(root).store_path
    try:
        api.add_model(sp, f"{MODULE}:Nota", py)
        api.create_document(sp, "Nota", "a.md", {"title": "A", "nombre": "x"}, "a", py)
        yield tmp_path, root, sp, py
    finally:
        sys.path.remove(py)
        sys.modules.pop(MODULE, None)
        invalidate_runtime_cache()


def _invalidate(root: Path) -> Path:
    """Deja el documento inválido quitándole el campo requerido `nombre` del Markdown."""
    path = root / "a.md"
    text = path.read_text(encoding="utf-8")
    broken = "".join(line for line in text.splitlines(keepends=True) if not line.startswith("nombre:"))
    assert broken != text and "nombre:" not in broken
    path.write_text(broken, encoding="utf-8")
    invalidate_runtime_cache()
    return path


def test_fields_update_repara_un_documento_invalido_por_un_campo_faltante(store):
    tmp, root, sp, py = store
    path = _invalidate(root)
    assert api.check_store(sp, root, py)["ok"] is False

    assert cli_main(["fields", "update", "docs/a/nombre", "reparado", "--store", str(sp), "--pythonpath", py]) == 0

    assert "nombre: reparado" in path.read_text(encoding="utf-8")
    assert api.check_store(sp, root, py)["ok"] is True


def test_fields_update_que_no_repara_sigue_rechazando(store):
    tmp, root, sp, py = store
    path = _invalidate(root)
    before = path.read_text(encoding="utf-8")

    # Escribir otro campo no deja válido el documento: se rechaza y no se escribe nada.
    with pytest.raises(SystemExit):
        cli_main(["fields", "update", "docs/a/title", "Otro", "--store", str(sp), "--pythonpath", py])

    assert path.read_text(encoding="utf-8") == before
    assert api.check_store(sp, root, py)["ok"] is False
