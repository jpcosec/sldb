"""Los ids de sección conservan las letras Unicode (tildes, ñ) en todas las reglas de slug."""

from __future__ import annotations

import pytest

from sldb.stores.documents.records.utils import _slugify as records_slugify
from sldb.links.render import _slug as render_slug
from sldb.store.section_rebuild import _extract_sections, _slugify as rebuild_slugify
from sldb.store.semantic import _slugify as semantic_slugify


@pytest.mark.parametrize("title,expected", [
    ("Qué hace y para quién", "qué-hace-y-para-quién"),
    ("Niño y niña", "niño-y-niña"),
    ("ÁÉÍÓÚ ¡Acción!", "áéíóú-acción"),
    ("Hola   Mundo...", "hola-mundo"),
    ("  --Ya está--  ", "ya-está"),
])
def test_section_slugs_keep_unicode_letters(title: str, expected: str) -> None:
    assert records_slugify(title) == expected
    assert rebuild_slugify(title) == expected
    assert semantic_slugify(title) == expected
    assert render_slug(title) == expected


def test_section_slug_fallback() -> None:
    assert records_slugify("¡¿?!") == "section"
    assert rebuild_slugify("") == "section"
    assert semantic_slugify("") == ""
    assert render_slug("") == ""


def test_extracted_section_slug_keeps_tildes() -> None:
    sections = _extract_sections("# Qué hace y para quién\n\n## El niño\n")
    assert [s["slug"] for s in sections] == ["qué-hace-y-para-quién", "el-niño"]
    assert sections[1]["path"] == "qué-hace-y-para-quién/el-niño"
