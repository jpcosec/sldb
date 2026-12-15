"""El mapa de la wiki del spec no queda viejo: cada página tiene su fila.

`docs/spec/mapa-al-store.md` lleva una fila por cada `docs/spec/**/*.md`
(incluido el propio mapa). Este test falla si una página nueva no tiene
fila, si una fila apunta a un archivo que ya no existe o si se duplica.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MAP = ROOT / "docs" / "spec" / "mapa-al-store.md"
ROW = re.compile(r"^\| (docs/spec/[^ |]+\.md) \|", re.MULTILINE)


def test_spec_map_covers_every_spec_page():
    assert MAP.is_file(), f"missing map: {MAP.relative_to(ROOT)}"
    mapped = ROW.findall(MAP.read_text(encoding="utf-8"))

    assert len(mapped) == len(set(mapped)), "duplicate rows in mapa-al-store.md"

    on_disk = {
        p.relative_to(ROOT).as_posix()
        for p in (ROOT / "docs" / "spec").rglob("*.md")
    }
    assert set(mapped) == on_disk, (
        f"missing rows: {sorted(on_disk - set(mapped))}; "
        f"stale rows: {sorted(set(mapped) - on_disk)}"
    )
