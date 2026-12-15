"""Exportar la composición de un store a un sitio HTML estático (`export_static_site`).

El store sintético siembra una vista de portada sin parámetros (una sección por modelo) y una
vista de página por tipo, cada una con un único parámetro requerido que recibe el nombre del
documento. La exportación genera `index.html` (la portada), una página por documento enlazada
desde ella, `search-index.json`/`search.html` y un manifiesto; regenerar da los mismos bytes.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

import sldb.api as api
from sldb.core.exceptions import SLDBDocumentTargetError, SLDBValidationError

MODULE = "sldb_static_export_models_t195"
MODELS = '''from pydantic import BaseModel, Field
from sldb.models.structured_doc import StructuredNLDoc


class Beta(StructuredNLDoc):
    __template__ = "---\\nkind: ⸢rev•kind⸥\\n---\\n\\n# ⸢rev•title⸥\\n\\n## Resumen\\n\\n⸢rev,markdown•summary⸥"
    title: str = Field(description="Título.")
    kind: str = Field(description="Clase del documento.")
    summary: str = Field(default="", description="Resumen en Markdown.")


class Alpha(StructuredNLDoc):
    __references__ = ["beta"]
    __template__ = "---\\nbeta: ⸢rev•beta⸥\\n---\\n\\n# ⸢rev•title⸥\\n\\n## Resumen\\n\\n⸢rev,markdown•summary⸥"
    title: str = Field(description="Título.")
    beta: str = Field(default="", description="La Beta que nombra (`Beta:<name>`).")
    summary: str = Field(default="", description="Resumen en Markdown.")


class Diagram(BaseModel):
    id: str = Field(default="", description="Id o ref del documento del ítem.")
    ref: str = Field(default="", description="Ref del documento del ítem.")
    model: str = Field(default="", description="Modelo del documento del ítem.")
    name: str = Field(default="", description="Nombre del documento del ítem.")
    title: str = Field(default="", description="Título del ítem.")
    diagram_type: str = Field(default="", description="Tipo de diagrama.")


class Category(BaseModel):
    name: str = Field(description="Nombre de la categoría.")
    diagrams: list[Diagram] = Field(description="Ítems de la categoría.")


class CompositionDoc(StructuredNLDoc):
    __template__ = "---\\ncategories: ⸢rev•categories⸥\\n---\\n\\n# ⸢rev•title⸥"
    title: str = Field(description="Título de la composición.")
    categories: list[Category] = Field(description="Categorías con sus ítems.")
'''

PAGE_VIEWS = {"Alpha": "pagina-alpha", "Beta": "pagina-beta"}


def _view(name: str, title: str, model: str, **extra: object) -> dict:
    return {
        "id": name,
        "name": name,
        "title": title,
        **extra,
        "sections": [],
    }


class World:
    def __init__(self, base: Path) -> None:
        self.root, self.py = base / "world", str(base)
        self.root.mkdir()
        self.store = api.init_store(self.root).store_path
        for ref in (f"{MODULE}:Alpha", f"{MODULE}:Beta", f"{MODULE}:CompositionDoc", "sldb.models.notation_models:ViewDoc"):
            api.add_model(self.store, ref, self.py)
        self.doc("Beta", "b1", {"title": "Beta uno", "kind": "principal", "summary": "Cuerpo beta."})
        self.doc("Alpha", "a1", {"title": "Alfa uno", "beta": "Beta:b1", "summary": "Texto alfa."})
        self.doc("Alpha", "a2", {"title": "Alfa dos", "beta": "", "summary": "Segundo alfa."})
        portada = {
            **_view("portada", "Portada sintética", ""),
            "sections": [
                {"key": "alphas", "select": {"model": "Alpha"}, "fields": ["title", "beta"]},
                {"key": "betas", "select": {"model": "Beta"}, "fields": ["title"]},
            ],
        }
        self.doc("ViewDoc", "portada", portada)
        catalogo = {
            "title": "Catálogo sintético",
            "categories": [
                {"name": "Alphas", "diagrams": [
                    {"id": "Alpha:a1", "title": "Alfa uno", "diagram_type": "activity"},
                    {"model": "Alpha", "name": "a2", "title": "Alfa dos", "diagram_type": "activity"},
                ]},
                {"name": "Betas", "diagrams": [
                    {"ref": "Beta:b1", "title": "Beta uno", "diagram_type": "activity"},
                ]},
            ],
        }
        self.doc("CompositionDoc", "catalog", catalogo)
        for name, model in (("pagina-alpha", "Alpha"), ("pagina-beta", "Beta")):
            page = {
                **_view(name, f"Página de {model}", model),
                "params": [{"name": "doc", "required": True}],
                "sections": [{"key": "doc", "select": {"model": model, "ref": "{doc}"}, "fields": ["*"]}],
            }
            self.doc("ViewDoc", name, page)

    def doc(self, model: str, name: str, payload: dict) -> None:
        api.create_document(self.store, model, self.root / model.lower() / f"{name}.md", payload, name, self.py)

    def export(self, out: Path, **extra: object):
        return api.export_static_site(
            self.store, out, cover_view="portada", page_views=PAGE_VIEWS, pythonpath=self.py, **extra
        )

    def export_catalog(self, out: Path, **extra: object):
        return api.export_static_site(
            self.store, out, cover_document="CompositionDoc/catalog",
            page_views=PAGE_VIEWS, pythonpath=self.py, **extra,
        )


@pytest.fixture
def world(tmp_path: Path):
    (tmp_path / f"{MODULE}.py").write_text(MODELS, encoding="utf-8")
    sys.path.insert(0, str(tmp_path))
    try:
        yield World(tmp_path)
    finally:
        sys.path.remove(str(tmp_path))
        sys.modules.pop(MODULE, None)


def _tree(root: Path) -> dict[str, bytes]:
    return {str(p.relative_to(root)): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()}


def test_exports_one_page_per_document_linked_from_the_cover(world: World, tmp_path: Path) -> None:
    out = tmp_path / "site"
    report = world.export(out)

    assert [p.export_id for p in report.pages] == ["Alpha:a1", "Alpha:a2", "Beta:b1"]
    assert [p.view for p in report.pages] == ["pagina-alpha", "pagina-alpha", "pagina-beta"]
    assert report.cover == "portada"
    for name in ("index.html", "search.html", "search-index.json", "manifest.json",
                 "alpha-a1.html", "alpha-a2.html", "beta-b1.html"):
        assert (out / name).is_file(), name
    assert set(report.files) == set(_tree(out))

    index = (out / "index.html").read_text(encoding="utf-8")
    assert "Portada sintética" in index
    for page in report.pages:
        assert f'href="{page.url}"' in index

    alpha = (out / "alpha-a1.html").read_text(encoding="utf-8")
    assert "Alfa uno" in alpha  # la ficha
    assert "<h2>Resumen</h2>" in alpha and "Texto alfa." in alpha  # el cuerpo Markdown
    assert 'href="beta-b1.html"' in alpha  # el enlace saliente a la página exportada
    assert 'data-view="pagina-alpha"' in alpha  # el resultado de su vista de página, incrustado

    beta = (out / "beta-b1.html").read_text(encoding="utf-8")
    assert "Beta uno" in beta
    assert 'href="alpha-a1.html"' in beta  # enlazado desde: el referrer Alpha:a1

    search = json.loads((out / "search-index.json").read_text(encoding="utf-8"))
    assert [(e["export_id"], e["url"]) for e in search] == [(p.export_id, p.url) for p in report.pages]
    assert "Texto alfa." in search[0]["text"] and search[1]["title"] == "Alfa dos"


def test_regenerating_gives_the_same_bytes_and_removes_stale_pages(world: World, tmp_path: Path) -> None:
    out = tmp_path / "site"
    world.export(out)
    first = _tree(out)

    other = tmp_path / "site2"
    world.export(other)
    assert _tree(other) == first

    stale = out / "stale.html"
    stale.write_text("viejo", encoding="utf-8")
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    manifest["files"] = sorted([*manifest["files"], "stale.html"])
    (out / "manifest.json").write_text(json.dumps(manifest, sort_keys=True) + "\n", encoding="utf-8")

    world.export(out)
    assert not stale.exists()
    assert _tree(out) == first


def test_an_unknown_cover_view_is_refused_naming_it(world: World, tmp_path: Path) -> None:
    with pytest.raises(SLDBDocumentTargetError, match="nope"):
        api.export_static_site(world.store, tmp_path / "site", cover_view="nope", pythonpath=world.py)


def _fake_renderer(doc):
    return f'<svg data-diagram="{doc["export_id"]}"><text>{doc.title}</text></svg>'


def test_a_composition_cover_indexes_by_category_and_pages_each_item(world: World, tmp_path: Path) -> None:
    out = tmp_path / "site"
    report = world.export_catalog(out)

    assert report.cover == "CompositionDoc/catalog"
    assert [p.export_id for p in report.pages] == ["Alpha:a1", "Alpha:a2", "Beta:b1"]
    index = (out / "index.html").read_text(encoding="utf-8")
    assert "Catálogo sintético" in index
    assert "<h2>Alphas</h2>" in index and "<h2>Betas</h2>" in index
    assert index.index("Alphas") < index.index("alpha-a1.html") < index.index("Betas")
    for page in report.pages:
        assert (out / page.url).is_file()
        assert "data-item-renderer" not in (out / page.url).read_text(encoding="utf-8")

    # La misma composición entra por cover_view, y regenerar da los mismos bytes.
    other = tmp_path / "site2"
    via_view = api.export_static_site(world.store, other, cover_view="CompositionDoc/catalog", page_views=PAGE_VIEWS, pythonpath=world.py)
    assert via_view.cover == "CompositionDoc/catalog"
    assert _tree(other) == _tree(out)
    again = tmp_path / "site3"
    world.export_catalog(again)
    assert _tree(again) == _tree(out)


def test_the_item_renderer_embeds_its_output_in_each_page(world: World, tmp_path: Path) -> None:
    out = tmp_path / "site"
    report = world.export_catalog(out, item_renderer=_fake_renderer)
    for page in report.pages:
        html = (out / page.url).read_text(encoding="utf-8")
        assert f'data-diagram="{page.export_id}"' in html and page.title in html
        assert "Alfa uno" in html or "Beta uno" in html or "Alfa dos" in html  # la ficha sigue

    # También con portada ViewDoc; sin renderizador no hay sección incrustada.
    plain = tmp_path / "plain"
    world.export(plain)
    assert "data-diagram" not in (plain / "alpha-a1.html").read_text(encoding="utf-8")
    rendered = tmp_path / "rendered"
    world.export(rendered, item_renderer=_fake_renderer)
    assert 'data-diagram="Alpha:a1"' in (rendered / "alpha-a1.html").read_text(encoding="utf-8")


def test_a_composition_item_naming_no_document_is_refused(world: World, tmp_path: Path) -> None:
    world.doc("CompositionDoc", "roto", {"title": "Roto", "categories": [{"name": "X", "diagrams": [{"id": "Alpha:nope"}]}]})
    with pytest.raises(SLDBDocumentTargetError, match="Alpha:nope"):
        api.export_static_site(world.store, tmp_path / "site", cover_document="CompositionDoc/roto", pythonpath=world.py)


def test_two_covers_at_once_are_refused(world: World, tmp_path: Path) -> None:
    with pytest.raises(SLDBValidationError, match="only one cover"):
        api.export_static_site(world.store, tmp_path / "site", cover_view="portada", cover_document="CompositionDoc/catalog", pythonpath=world.py)
