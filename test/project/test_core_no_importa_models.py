"""Arquitectura: ningún módulo de `sldb.core` importa `sldb.models` en ejecución.

El ciclo core-models impide el corte en componentes: el renderizador solo
necesitaba el tipo para anotar, así que ese import vive bajo `TYPE_CHECKING`.
Un import diferido dentro de una función también es ejecución y también cuenta.
"""

import ast
from pathlib import Path

SRC = Path(__file__).parents[2] / "components" / "sldb" / "core"


def _es_type_checking(node: ast.If) -> bool:
    test = node.test
    if isinstance(test, ast.Name):
        return test.id == "TYPE_CHECKING"
    return isinstance(test, ast.Attribute) and test.attr == "TYPE_CHECKING"


def _imports_models(node) -> list[str]:
    """Módulos `sldb.models.*` importados en ejecución bajo `node`."""
    found = []
    for child in ast.iter_child_nodes(node):
        if isinstance(child, ast.If) and _es_type_checking(child):
            continue
        if isinstance(child, ast.ImportFrom) and child.module and child.module.startswith("sldb.models"):
            found.append(child.module)
        elif isinstance(child, ast.Import):
            found += [a.name for a in child.names if a.name.startswith("sldb.models")]
        else:
            found += _imports_models(child)
    return found


def test_core_no_importa_models_en_ejecucion():
    offenders = []
    for path in sorted(SRC.rglob("*.py")):
        mods = _imports_models(ast.parse(path.read_text(encoding="utf-8")))
        offenders += [f"{path.relative_to(SRC)}: {m}" for m in mods]
    assert not offenders, "sldb.core importa sldb.models en ejecución:\n" + "\n".join(offenders)
