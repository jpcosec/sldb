"""Text and search primitives: `text_extract`, `text_render`, `search_text`."""

from __future__ import annotations

import fnmatch
import re
from pathlib import Path
from typing import Any
import sldb.api as api

from .envelope import missing, rejected, require, scope, usage

SKIP_DIRS = {".git", ".sldb", ".sldb_cache", "__pycache__", "node_modules"}


def _registered_model(ctx: Any, text: str) -> Any:
    if ":" in text and not api.is_model_registered(ctx.store_path, text):
        return api.resolve_model_ref(text, str(ctx.project_root))
    if not api.is_model_registered(ctx.store_path, text):
        raise missing(f"the store registers no model named {text!r}", {"model": text})
    return api.load_registered_model(ctx.store_path, text).model_type


def _model_type(ctx: Any, request: dict[str, Any]) -> Any:
    """The model class a text primitive works with: a registered name, or a `module:Class` ref."""
    model = request.get("model")
    if model is None:
        raise usage("name the model with `model` (a registered model name or `module:Class`)")
    if isinstance(model, dict):
        raise rejected("a model shape as data is not a class sldb can extract with yet; declare it with `models_declare` and name it", {"model": model})
    return _registered_model(ctx, str(model))


def text_extract(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Extract a payload from Markdown text under a model, without touching the store."""
    require(request, "text")
    return dict(api.extract_payload(_model_type(ctx, request), request["text"]))


def text_render(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Render a payload to Markdown under a model, without touching the store."""
    require(request, "payload")
    report = api.render_model_with_roundtrip(str(request.get("model")), request["payload"], store_path=ctx.store_path, pythonpath=str(ctx.project_root))
    if not report["ok"]:
        raise rejected("the payload does not render and extract back unchanged", {"differences": report["differences"]})
    return {"text": report["markdown"]}


def _project_files(ctx: Any) -> Any:
    for path in sorted(ctx.project_root.rglob("*")):
        if path.is_file() and not SKIP_DIRS & set(path.relative_to(ctx.project_root).parts):
            yield path, str(path.relative_to(ctx.project_root))


def _line_matches(line: str, query: str, pattern: Any) -> bool:
    return bool(pattern.search(line)) if pattern else query in line


def _line_hits(path: Path, rel: str, query: str, mode: str, pattern: Any) -> list[dict[str, Any]]:
    if mode == "glob":
        return [{"file": rel, "line": None, "text": rel}] if fnmatch.fnmatch(rel, query) else []
    lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    return [{"file": rel, "line": number, "text": line} for number, line in enumerate(lines, 1) if _line_matches(line, query, pattern)]


def _repo_hits(ctx: Any, query: str, mode: str, limit: int) -> tuple[list[dict[str, Any]], int, bool]:
    hits: list[dict[str, Any]] = []
    scanned, pattern = 0, re.compile(query) if mode == "regex" else None
    for path, rel in _project_files(ctx):
        scanned += 1
        hits += _line_hits(path, rel, query, mode, pattern)
        if len(hits) > limit:
            return hits[:limit], scanned, True
    return hits, scanned, False


def search_text(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Find text in the store's records (`corpus: store`) or in the project files (`corpus: repo`)."""
    require(request, "query")
    query, mode, limit = str(request["query"]), request.get("mode") or "texto", int(request.get("limit") or 50)
    if request.get("corpus") == "repo":
        hits, scanned, truncated = _repo_hits(ctx, query, mode, limit)
        return {"hits": hits, "scope": scope(scanned, complete=not truncated, truncated=truncated)}
    if mode == "glob":
        raise usage("`glob` mode searches file names over the repo corpus, not the store records")
    hits = api.search(ctx.store_path, query, regex=(mode == "regex"), limit=limit).get("results", [])
    return {"hits": hits, "scope": scope(len(hits), complete=len(hits) < limit, truncated=len(hits) >= limit)}
