"""Solo hay una clase `SpecDoc`: la integrada en sldb.

El `SpecDoc` local de `docs/models.py` (title/body) colisionaba en el
registro con el integrado (`sldb.models.notation.spec_doc`): dos clases
distintas bajo el mismo nombre de modelo. No tenía documentos en este
store (ningún `include` con `model: SpecDoc`), así que se borra junto
con su entrada en el registro del store.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_docs_models_declares_no_own_specdoc():
    import docs.models

    own = [
        name
        for name, value in vars(docs.models).items()
        if name == "SpecDoc" and isinstance(value, type) and value.__module__ == "docs.models"
    ]
    assert own == []


def test_store_registry_does_not_point_specdoc_to_docs_models():
    declaration = (ROOT / ".sldb" / "store.yaml").read_text(encoding="utf-8")
    assert "docs.models:SpecDoc" not in declaration


def test_the_only_specdoc_is_the_builtin():
    from sldb.models.notation.spec_doc import SpecDoc

    assert SpecDoc.__module__ == "sldb.models.notation.spec_doc"
