"""`sldb.api.lint_plugin_interface` y `sldb plugins lint`: la interfaz de un plugin, por AST.

Una interfaz buena (docstrings en español y nombres de dominio) pasa; una función
pública sin docstring, un parámetro genérico de sldb (`payload`) o una función con
nombre genérico (`create_document`) salen nombrados y el CLI da 1. El módulo del
plugin no se importa: el chequeo es por AST sobre su archivo.
"""

from __future__ import annotations

import sys
from pathlib import Path

import sldb.api as api
from sldb.cli.main import main as cli_main

GOOD = '''"""Operaciones del plugin de ejemplo."""

__all__ = ["add_task", "close_task"]


def add_task(title: str, kind: str) -> str:
    """Agrega una tarea con ese título y clase."""
    return title


def close_task(task_id: str, reason: str) -> None:
    """Cierra la tarea indicada con ese motivo."""
'''
BAD = '''"""Operaciones del plugin de ejemplo."""

__all__ = ["add_task", "create_document", "close_task"]


def add_task(payload):
    return payload


def create_document(title: str) -> str:
    """Crea un documento: nombre genérico de sldb prohibido en una interfaz."""
    return title


def close_task(task_id: str, reason: str) -> None:
    """Cierra la tarea indicada con ese motivo."""
'''


def _interface(tmp_path: Path, source: str, name: str = "interface.py") -> Path:
    path = tmp_path / name
    path.write_text(source, encoding="utf-8")
    return path


def test_good_interface_has_no_findings(tmp_path: Path):
    assert api.lint_plugin_interface(_interface(tmp_path, GOOD)) == []
    assert api.lint_plugin_interface(str(_interface(tmp_path, GOOD))) == []


def test_missing_docstring_generic_parameter_and_name_are_named(tmp_path: Path):
    problems = api.lint_plugin_interface(_interface(tmp_path, BAD))
    assert any("add_task" in p and "docstring" in p for p in problems)
    assert any("add_task" in p and "payload" in p for p in problems)
    assert any("create_document" in p for p in problems)
    assert not any("close_task" in p for p in problems)


def test_generic_names_and_write_verbs_are_named(tmp_path: Path):
    source = (
        '"""Operaciones."""\n\n__all__ = ["rename"]\n\n\n'
        'def rename(model, document, doc_id):\n    """Renombra algo."""\n'
    )
    problems = api.lint_plugin_interface(_interface(tmp_path, source))
    joined = "\n".join(problems)
    for generic in ("model", "document", "doc_id"):
        assert generic in joined
    write_source = (
        '"""Operaciones."""\n\n__all__ = ["delete_document"]\n\n\n'
        'def delete_document(task_id: str) -> None:\n    """Borra una tarea."""\n'
    )
    problems = api.lint_plugin_interface(_interface(tmp_path, write_source))
    assert any("delete_document" in p for p in problems)


def test_only_exported_public_functions_are_checked(tmp_path: Path):
    source = (
        '"""Operaciones."""\n\n__all__ = ["add_task"]\n\n\n'
        'def add_task(title: str) -> str:\n    """Agrega una tarea."""\n    return title\n\n\n'
        'def helper(payload):\n    return payload\n\n\n'
        'def _private(payload):\n    return payload\n'
    )
    assert api.lint_plugin_interface(_interface(tmp_path, source)) == []


def test_dotted_module_is_resolved_without_importing_it(tmp_path: Path, monkeypatch):
    package = tmp_path / "demo_plugin"
    package.mkdir()
    (package / "interface.py").write_text(GOOD, encoding="utf-8")
    monkeypatch.syspath_prepend(str(tmp_path))
    assert api.lint_plugin_interface("demo_plugin.interface") == []
    assert "demo_plugin.interface" not in sys.modules


def test_cli_exit_codes(tmp_path: Path, capsys):
    good = _interface(tmp_path, GOOD, "good.py")
    bad = _interface(tmp_path, BAD, "bad.py")
    assert cli_main(["plugins", "lint", str(good)]) == 0
    capsys.readouterr()
    assert cli_main(["plugins", "lint", str(bad)]) == 1
    out = capsys.readouterr().out
    assert "add_task" in out and "payload" in out and "create_document" in out
