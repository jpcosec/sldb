from __future__ import annotations

from http.server import BaseHTTPRequestHandler
from pathlib import Path
from typing import Any

from sldb.stores.schema.model_registry.model_reference import resolve_model_ref
from sldb.cli.serve.health import health_payload
from sldb.cli.serve.hydra_doc import api_documentation
from sldb.cli.serve.annotations_routes import dispatch_annotations
from sldb.cli.serve.docs_create_route import dispatch_docs_or_create
from sldb.cli.serve.docs_select_routes import dispatch_docs_select
from sldb.cli.serve.edges_documents_routes import dispatch_edges
from sldb.cli.serve.edges_rewrite_routes import dispatch_edges_rewrite
from sldb.cli.serve.document_routes import DOCUMENT_ROUTES, dispatch_document
from sldb.cli.serve.corpus_routes import corpus_rank
from sldb.cli.serve.events_routes import dispatch_events
from sldb.cli.serve.find_routes import dispatch_find
from sldb.cli.serve.graph_routes import dispatch_graph
from sldb.cli.serve.lint_routes import dispatch_lint
from sldb.cli.serve.models_routes import dispatch_models
from sldb.cli.serve.ast_routes import dispatch_ast
from sldb.cli.serve.fields_routes import dispatch_fields
from sldb.cli.serve.project_graph_routes import dispatch_project_graph
from sldb.cli.serve.render_routes import dispatch_render
from sldb.cli.serve.responses import read_json_body
from sldb.cli.serve.save_routes import save_request
from sldb.cli.serve.schema import store_schema
from sldb.cli.serve.sections_routes import dispatch_sections
from sldb.cli.serve.similar_routes import similar_payload
from sldb.cli.serve.segments_routes import extract_segments_response
from sldb.cli.serve.changes_routes import CHANGE_ROUTES, dispatch_changes
from sldb.cli.serve.graph_payload import graph_payload
from sldb.cli.serve.stores_routes import dispatch_stores
from sldb.cli.serve.notations_routes import dispatch_notations, dispatch_projection_views
from sldb.cli.serve.views_routes import dispatch_views
from sldb.cli.serve.anchor_routes import dispatch_anchor
from sldb.cli.serve.anchor_selection_routes import dispatch_anchor_resolve, dispatch_anchor_resolve_query
from sldb.cli.serve.anchors_routes import dispatch_anchor_write, dispatch_anchors
from sldb.store.export import export_semantic_payload


def is_events_stream_route(route: str) -> bool:
    return route == "/events/stream"


def dispatch_get(
    handler: BaseHTTPRequestHandler,
    route: str,
    store_path: Path,
    project_root: Path,
    pythonpath: str,
) -> tuple[dict[str, Any], int]:
    handlers = {"/api-doc": lambda *_: api_documentation(), "/health": lambda *_: health_payload(store_path, project_root, pythonpath), "/schema": lambda *_: store_schema(store_path, pythonpath).model_dump(mode="json"), "/graph": lambda *_: graph_payload(store_path, pythonpath), "/semantic-export": lambda *_: export_semantic_payload(store_path, project_root, resolve_model_ref, pythonpath)}
    if route in handlers:
        return handlers[route](route), 200
    return _nested_get(handler, route, store_path, project_root, pythonpath)


def _nested_get(
    handler: BaseHTTPRequestHandler,
    route: str,
    store_path: Path,
    project_root: Path,
    pythonpath: str,
) -> tuple[dict[str, Any], int]:
    if route == "/edges" or route.startswith("/edges/"): return _edges_get(handler, route, store_path, pythonpath)
    if route.startswith("/graph/"): return dispatch_graph(handler, store_path)
    if route.startswith("/project-graph/"): return dispatch_project_graph(handler, store_path)
    if route in DOCUMENT_ROUTES: return dispatch_document(handler, route, store_path, project_root, pythonpath)
    if route == "/docs/select": return dispatch_docs_select(handler, store_path)
    if route == "/models" or route.startswith("/models/"): return dispatch_models(handler, "GET", route, store_path, project_root, pythonpath)
    if route == "/lint": return dispatch_lint(handler, store_path, project_root, pythonpath)
    if route == "/notations" or route.startswith("/notations/"): return dispatch_notations(handler, "GET", route, store_path, project_root, pythonpath)
    if route == "/views" or route.startswith("/views/"): return _views(handler, route, store_path, project_root, pythonpath)
    return _dispatch_reader(route, handler, store_path, project_root, pythonpath)


def _views(handler: BaseHTTPRequestHandler, route: str, store_path: Path, project_root: Path, pythonpath: str) -> tuple:
    # `/views/projection*` is SV02's (unchanged); any other `/views*` GET is a composed view (GD25).
    if route.startswith("/views/projection"): return dispatch_projection_views(handler, "GET", route, store_path, project_root, pythonpath)
    return dispatch_views(handler, route, store_path)


def _edges_get(handler: BaseHTTPRequestHandler, route: str, store_path: Path, pythonpath: str) -> tuple[dict[str, Any], int]:
    """`/edges/referrers` (GD22) answers a list; every other `/edges*` route reads as before."""
    if route == "/edges/referrers": return dispatch_edges_rewrite(handler, "GET", store_path, pythonpath)
    return dispatch_edges(handler, store_path, pythonpath)


def _dispatch_reader(route: str, handler: BaseHTTPRequestHandler, store_path: Path, project_root: Path, pythonpath: str) -> tuple[dict[str, Any], int]:
    if route == "/stores" or route == "/stores/check": return dispatch_stores(handler, route, store_path, project_root, pythonpath)
    if route == "/corpus/rank": return corpus_rank(handler, store_path, pythonpath)
    if route == "/similar": return similar_payload(handler, store_path)
    if route == "/fields": return dispatch_fields(handler, store_path, project_root, pythonpath)
    if route == "/sections": return dispatch_sections(handler, store_path, project_root, pythonpath)
    if route == "/ast": return dispatch_ast(handler, store_path, project_root, pythonpath)
    if route == "/find": return dispatch_find(handler, store_path, project_root, pythonpath)
    if route == "/extract" or route == "/render": return dispatch_render(handler, route, store_path, project_root, pythonpath)
    if route.startswith("/anchors"): return _anchors_get(handler, route, store_path, project_root, pythonpath)
    return _events_get(handler, route, store_path, pythonpath) or _unknown_route(route)


def _events_get(handler: BaseHTTPRequestHandler, route: str, store_path: Path, pythonpath: str) -> tuple[dict[str, Any], int] | None:
    if route == "/events": return dispatch_events(handler, store_path)
    return dispatch_annotations(handler, "GET", store_path, pythonpath) if route == "/annotations" else None


def _unknown_route(route: str) -> tuple[dict[str, Any], int]:
    return {"ok": False, "error": f"Unknown route: {route}"}, 404





def _anchors_get(handler: BaseHTTPRequestHandler, route: str, store_path: Path, project_root: Path, pythonpath: str) -> tuple[dict[str, Any], int]:
    if route == "/anchors/resolve-selection": return dispatch_anchor_resolve_query(handler, project_root)
    if route == "/anchors" or route == "/anchors/coverage": return dispatch_anchors(route, store_path, pythonpath)
    return dispatch_anchor(handler, route, store_path, project_root, pythonpath)


def _pre_save_post(handler: BaseHTTPRequestHandler, route: str, store_path: Path, project_root: Path, pythonpath: str) -> tuple[dict[str, Any], int] | None:
    if route in CHANGE_ROUTES: return dispatch_changes(handler, route, store_path)
    if route == "/anchors/resolve-selection": return dispatch_anchor_resolve(handler, project_root)
    if route == "/anchors": return dispatch_anchor_write(handler, store_path, project_root, pythonpath)
    if route == "/annotations": return dispatch_annotations(handler, "POST", store_path, pythonpath)
    return None


def dispatch_post(
    handler: BaseHTTPRequestHandler,
    route: str,
    store_path: Path,
    project_root: Path,
    pythonpath: str,
) -> tuple[dict[str, Any], int]:
    if route == "/edges/rewrite": return dispatch_edges_rewrite(handler, "POST", store_path, pythonpath)
    if route.startswith("/models/"): return dispatch_models(handler, "POST", route, store_path, project_root, pythonpath)
    if route == "/docs" or route.startswith("/docs/"): return dispatch_docs_or_create(handler, route, store_path, project_root, pythonpath)
    if route == "/extract/segments": return extract_segments_response(read_json_body(handler), store_path, pythonpath)
    if route.startswith("/notations/"): return dispatch_notations(handler, "POST", route, store_path, project_root, pythonpath)
    if route.startswith("/views/projection"): return dispatch_projection_views(handler, "POST", route, store_path, project_root, pythonpath)
    pre_save = _pre_save_post(handler, route, store_path, project_root, pythonpath)
    if pre_save is not None: return pre_save
    if route != "/save": return {"ok": False, "error": f"Unknown route: {route}"}, 404
    return save_request(read_json_body(handler), store_path, project_root, pythonpath)

