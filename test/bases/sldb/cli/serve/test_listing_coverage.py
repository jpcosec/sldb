"""La cobertura de atomos por entrada en los listados de `sldb serve`.

`/notations` lista los specs del store y `/views/projection` las vistas de
proyeccion; cada entrada trae `coverage: {covered, total}` calculado sobre los
atomos que declara (los `atom_refs` de los `SpecNodeDoc` del spec, o de los que
la vista selecciona): cuanta de esas referencias existe en el store. Sin atomos
declarados, `coverage` es `null`.
"""

from __future__ import annotations

import json
import sys
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.request import Request, urlopen

import pytest

import sldb.api as api
from sldb.cli.serve.http_server import build_handler

MODULE = "listing_coverage_models"
MODELS = '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class AtomDoc(StructuredNLDoc):
    __template__ = "# ⸢rev•title⸥"
    title: str = Field(description="Title.")
'''


@pytest.fixture
def store(tmp_path):
    (tmp_path / f"{MODULE}.py").write_text(MODELS, encoding="utf-8")
    sys.path.insert(0, str(tmp_path))
    root = tmp_path / "repo"
    root.mkdir()
    store_path = api.init_store(root).store_path
    api.add_model(store_path, f"{MODULE}:AtomDoc", str(tmp_path))
    for ref in ("sldb.models.notation.spec_doc:SpecDoc", "sldb.models.notation.spec_node_doc:SpecNodeDoc",
                "sldb.models.notation.view_doc:ViewDoc"):
        api.add_model(store_path, ref, str(tmp_path))

    def doc(model, name, payload):
        api.create_document(store_path, model, root / "docs" / f"{name}.md", payload, name, str(tmp_path))

    def node(spec, element, atom_refs):
        doc("SpecNodeDoc", f"{spec}.{element}", {
            "id": f"{spec}.{element}", "title": element, "spec": f"SpecDoc:{spec}", "element": element,
            "atom_refs": atom_refs,
        })

    def spec(name, elements):
        doc("SpecDoc", name, {
            "id": name, "title": name, "diagram_type": "component", "version": "1",
            "spec_path": f"{name}.yml", "sha256": "x",
            "nodes": [f"SpecNodeDoc:{name}.{element}" for element in elements],
        })

    doc("AtomDoc", "a1", {"title": "A1"})
    doc("AtomDoc", "a2", {"title": "A2"})
    node("spec1", "n1", ["AtomDoc:a1", "AtomDoc:a2"])
    node("spec1", "n2", ["AtomDoc:a3", "AtomDoc:a1"])
    spec("spec1", ["n1", "n2"])
    node("spec2", "n1", [])
    spec("spec2", ["n1"])
    doc("ViewDoc", "main", {
        "id": "main", "name": "main", "title": "Main",
        "nodes": [{"model": "SpecNodeDoc", "where": 'spec = "SpecDoc:spec1"'}],
    })
    doc("ViewDoc", "empty", {
        "id": "empty", "name": "empty", "title": "Empty",
        "nodes": [{"model": "SpecNodeDoc", "where": 'spec = "SpecDoc:spec2"'}],
    })
    yield store_path
    sys.path.remove(str(tmp_path))
    sys.modules.pop(MODULE, None)


@pytest.fixture
def base_url(store):
    handler = build_handler(str(store), str(store.parent.parent), cors=False)
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def _get(url):
    with urlopen(Request(url, method="GET"), timeout=5) as response:
        return json.loads(response.read().decode("utf-8"))


def test_notations_listing_covers_each_spec_atoms(base_url):
    body = _get(f"{base_url}/notations")
    coverage = {entry["ref"]: entry["coverage"] for entry in body["specs"]}
    assert coverage == {"SpecDoc:spec1": {"covered": 2, "total": 3}, "SpecDoc:spec2": None}


def test_projection_views_listing_covers_each_view_atoms(base_url):
    body = _get(f"{base_url}/views/projection")
    coverage = {entry["ref"]: entry["coverage"] for entry in body["views"]}
    assert coverage == {"ViewDoc:main": {"covered": 2, "total": 3}, "ViewDoc:empty": None}
