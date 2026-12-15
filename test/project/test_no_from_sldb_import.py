"""Ningún archivo de components/, bases/ ni test/ importa desde la raíz de sldb.

Los nombres públicos se piden al módulo dueño (p. ej. el modelo de documento
desde su módulo en models) o a la fachada (import sldb.api …). La raíz sigue
reexportando para consumidores externos, pero el propio repo no la usa: así,
cuando esos consumidores migren, la raíz perezosa y su parche podrán borrarse
sin tocar este árbol.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DIRS = ("components", "bases", "test")
# Con \s (no el texto literal) para que este mismo archivo no se acuse solo.
PATTERN = re.compile(r"from\s+sldb\s+import\b")


def test_no_root_imports_in_components_bases_or_test():
    offenders = []
    for name in DIRS:
        for path in sorted((ROOT / name).rglob("*.py")):
            if path.resolve() == Path(__file__).resolve():
                continue
            for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if PATTERN.search(line):
                    offenders.append(f"{path.relative_to(ROOT)}:{n}: {line.strip()}")
    assert not offenders, "imports desde la raíz de sldb:\n" + "\n".join(offenders)
