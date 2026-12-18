"""AnnotationDoc over `sldb serve` and `sldb.api`: create on a SpecNodeDoc, list by target, graph edge, refusals."""

from __future__ import annotations

from pathlib import Path
from urllib.error import HTTPError

import pytest
from pydantic import ValidationError

import sldb.api as api
from sldb.cli.serve.hydra_doc import documented_routes
from sldb.models.annotation_doc import AnnotationDoc
from test_serve import _build_store, _request_json, _serve, _stop

NODE = "SpecNodeDoc:flow.start"
SPEC = {"title": "Start", "spec": "SpecDoc:flow", "element": "start"}


def _world(tmp_path: Path) -> Path:
    store = _build_store(tmp_path)
    api.add_model(store, "sldb.models.notation_models:SpecNodeDoc")
    api.create_document(store, "SpecNodeDoc", tmp_path / "start.md", {"id": "flow.start", **SPEC}, name="flow.start")
    return store


def _post(base: str, payload: dict, expected: int | None = None) -> tuple[int, dict]:
    return _request_json(f"{base}/annotations", method="POST", payload=payload, expected_error=expected)


def test_annotation_on_a_spec_node_is_listed_and_is_an_edge(tmp_path: Path) -> None:
    store = _world(tmp_path)
    server, thread, base = _serve(store)
    try:
        status, made = _post(base, {"target": NODE, "body": "Why **here**?", "creator": "ana", "motivation": "questioning", "selector_field": "title"})
        assert status == 200 and made["ok"] and made["id"].startswith("AnnotationDoc:") and made["version"]
        _, listed = _request_json(f"{base}/annotations?target={NODE}")
        [note] = listed["annotations"]
        assert (note["id"], note["target"], note["status"], note["motivation"]) == (made["id"], NODE, "open", "questioning")
        _, edges = _request_json(f"{base}/edges?id={NODE}")
        assert any(e["source"] == made["id"] and e["target"] == NODE for e in edges["edges"])
        assert _request_json(f"{base}/annotations?target=SimpleBook:book")[1]["annotations"] == []
    finally:
        _stop(server, thread)


def test_annotation_on_a_missing_target_is_rejected_and_writes_nothing(tmp_path: Path) -> None:
    store = _world(tmp_path)
    server, thread, base = _serve(store)
    try:
        status, error = _post(base, {"target": "SpecNodeDoc:flow.nope", "body": "x", "creator": "ana"}, expected=404)
        assert status == 404 and not error["ok"]
        assert _post(base, {"target": NODE, "body": "x", "creator": "ana", "motivation": "shouting"}, expected=422)[0] == 422
        assert _request_json(f"{base}/annotations?target={NODE}")[1]["annotations"] == []
        with pytest.raises(HTTPError):
            _request_json(f"{base}/annotations?target=SpecNodeDoc:flow.nope")
    finally:
        _stop(server, thread)


def test_python_api_creates_and_lists(tmp_path: Path) -> None:
    store = _world(tmp_path)
    api.create_annotation(store, NODE, {"body": "ok", "creator": "ana", "name": "note-1"})
    assert [a["name"] for a in api.list_annotations(store, "flow.start")] == ["note-1"]
    with pytest.raises(api.SLDBDocumentTargetError):
        api.create_annotation(store, "SpecNodeDoc:flow.nope", {"body": "x", "creator": "ana"})


def test_model_rejects_two_selectors_and_a_bad_moment() -> None:
    base = {"title": "t", "target": NODE, "body": "b", "creator": "c", "created": "2026-12-18T10:00:00+00:00"}
    assert AnnotationDoc(**base).status == "open"
    with pytest.raises(ValidationError):
        AnnotationDoc(**base, selector_field="title", selector_exact="Start")
    with pytest.raises(ValidationError):
        AnnotationDoc(**{**base, "created": "yesterday"})


def test_both_routes_are_in_the_api_doc() -> None:
    documented = {(method, path) for method, path, _ in documented_routes()}
    assert {("GET", "/annotations"), ("POST", "/annotations")} <= documented
