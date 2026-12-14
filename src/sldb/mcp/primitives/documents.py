"""Documents and text: `documents_read/write/patch/untrack/delete`, `text_extract/render`, `search_text`.

A document is named `Model:name` (or `Model/name`, or by separate `model`/`name` fields).
`documents_write` and `documents_patch` are the one-change shortcuts of §1: they run
`sldb.api.apply_batch` whole, with the caller's `expected_version`/`expected_hash` guard when given,
and answer the version the read side now exposes. `search_text` over the store is `sldb.api.search`;
over the repo it walks the project root (outside the store directory and its caches) line by line.
"""

from __future__ import annotations

import copy
import fnmatch
import re
from pathlib import Path
from typing import Any
import sldb.api as api

from .changes import apply_changes
from .envelope import conflict, doc_ref, export_id, missing, rejected, require, scope, slash, usage

SKIP_DIRS = {".git", ".sldb", ".sldb_cache", "__pycache__", "node_modules"}


def _exists(ctx: Any, doc: tuple[str, str]) -> bool:
    return bool(api.select_documents(ctx.store_path, {"ref": export_id(doc)}))


def _version(ctx: Any, doc: tuple[str, str]) -> str | None:
    return api.serialize_document(api.runtime_document(ctx.store_path, None, slash(doc)))["version"]


def _guard(request: dict[str, Any]) -> dict[str, Any]:
    out = {}
    if request.get("expected_version") is not None:
        out["expected_version"] = request["expected_version"]
    if request.get("expected_hash") is not None:
        out["expected_source_hash"] = request["expected_hash"]
    elif request.get("expected_source_hash") is not None:
        out["expected_source_hash"] = request["expected_source_hash"]
    return out


def _read_payload(ctx: Any, doc: tuple[str, str]) -> dict[str, Any]:
    return dict(api.runtime_document(ctx.store_path, None, slash(doc)).payload)


def documents_read(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """One document in one format: its payload (optionally only `parts`), its Markdown, or its AST."""
    doc = doc_ref(request)
    fmt = request.get("format") or "payload"
    if fmt == "markdown":
        return {"doc": export_id(doc), "format": fmt, "text": api.render_document_markdown(ctx.store_path, None, slash(doc)), "scope": scope(1)}
    if fmt == "ast":
        return {"doc": export_id(doc), "format": fmt, "ast": api.document_ast(ctx.store_path, ctx.project_root, None, slash(doc)), "scope": scope(1)}
    if fmt != "payload":
        raise usage(f"`format` is payload|markdown|ast, not {fmt!r}", {"format": fmt})
    payload = _read_payload(ctx, doc)
    parts = request.get("parts") or []
    if not parts or parts == ["fields"]:
        return {"doc": export_id(doc), "format": fmt, "payload": payload, "scope": scope(1)}
    values = {}
    for part in parts:
        try:
            values[part] = api.deep_get(payload, part)
        except Exception as error:
            raise rejected(f"{export_id(doc)} has no part {part!r}: {error}", {"doc": export_id(doc), "part": part}) from error
    return {"doc": export_id(doc), "format": fmt, "parts": values, "scope": scope(1)}


def documents_write(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Write a document's whole payload (creating it when the store does not track it yet)."""
    doc = doc_ref(request)
    require(request, "payload")
    action = "update" if _exists(ctx, doc) else "create"
    change = {"id": doc[1], "action": action, "model": doc[0], "payload": request["payload"], **_guard(request)}
    if action == "create" and request.get("path"):
        change["path"] = request["path"]
    result = apply_changes(ctx, [change])
    if result["rejections"]:
        raise rejected("the write was rejected", {"rejections": result["rejections"]})
    return {"doc": export_id(doc), "version": _version(ctx, doc), "batch": result["batch"], "alerts": result["alerts"]}


def documents_patch(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Set and remove dotted field paths of a tracked document, keeping the rest of its payload."""
    doc = doc_ref(request)
    payload = copy.deepcopy(_read_payload(ctx, doc))
    changed = []
    for path, value in (request.get("set") or {}).items():
        try:
            api.deep_set(payload, path, value, create=True)
        except Exception as error:
            raise rejected(f"cannot set {path!r} on {export_id(doc)}: {error}", {"doc": export_id(doc), "path": path}) from error
        changed.append(path)
    for path in request.get("remove") or []:
        try:
            api.deep_delete(payload, path)
        except Exception as error:
            raise rejected(f"cannot remove {path!r} from {export_id(doc)}: {error}", {"doc": export_id(doc), "path": path}) from error
        changed.append(path)
    if not changed:
        raise usage("`documents_patch` needs a non-empty `set` or `remove`")
    result = apply_changes(ctx, [{"id": doc[1], "action": "update", "model": doc[0], "payload": payload, **_guard(request)}])
    if result["rejections"]:
        raise rejected("the patch was rejected", {"rejections": result["rejections"]})
    return {"doc": export_id(doc), "version": _version(ctx, doc), "changed": changed, "batch": result["batch"]}


def documents_untrack(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Detach a document from the store; its file stays where it is."""
    doc = doc_ref(request)
    if not _exists(ctx, doc):
        raise missing(f"the store tracks no document named {export_id(doc)!r}", {"doc": export_id(doc)})
    ref = api.untrack_document(ctx.store_path, slash(doc), actor=ctx.actor)
    return {"doc": export_id(doc), "detached": True, "path": str(ref.path), "alerts": [a.as_dict() if hasattr(a, "as_dict") else a for a in ref.alerts]}


def documents_delete(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Retire a document; without `confirm` nothing happens, and the file is removed only with `remove_file`."""
    doc = doc_ref(request)
    if request.get("confirm") is not True:
        raise conflict("deleting needs `confirm: true`; nothing was deleted", {"doc": export_id(doc)})
    if not _exists(ctx, doc):
        raise missing(f"the store tracks no document named {export_id(doc)!r}", {"doc": export_id(doc)})
    if request.get("remove_file"):
        ref = api.delete_document(ctx.store_path, slash(doc), actor=ctx.actor)
        return {"doc": export_id(doc), "retired": True, "file_removed": True, "path": str(ref.path)}
    ref = api.untrack_document(ctx.store_path, slash(doc), actor=ctx.actor)
    return {"doc": export_id(doc), "retired": True, "detached": True, "file_removed": False, "path": str(ref.path)}


def _model_type(ctx: Any, request: dict[str, Any]) -> Any:
    """The model class a text primitive works with: a registered name, or a `module:Class` ref."""
    model = request.get("model")
    if model is None:
        raise usage("name the model with `model` (a registered model name or `module:Class`)")
    if isinstance(model, dict):
        raise rejected("a model shape as data is not a class sldb can extract with yet; declare it with `models_declare` and name it", {"model": model})
    text = str(model)
    if ":" in text and not api.is_model_registered(ctx.store_path, text):
        return api.resolve_model_ref(text, str(ctx.project_root))
    if not api.is_model_registered(ctx.store_path, text):
        raise missing(f"the store registers no model named {text!r}", {"model": text})
    return api.load_registered_model(ctx.store_path, text).model_type


def text_extract(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Extract a payload from Markdown text under a model, without touching the store."""
    require(request, "text")
    return dict(api.extract_payload(_model_type(ctx, request), request["text"]))


def text_render(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Render a payload to Markdown under a model, without touching the store."""
    require(request, "payload")
    model = request.get("model")
    report = api.render_model_with_roundtrip(str(model), request["payload"], store_path=ctx.store_path, pythonpath=str(ctx.project_root))
    if not report["ok"]:
        raise rejected("the payload does not render and extract back unchanged", {"differences": report["differences"]})
    return {"text": report["markdown"]}


def _repo_hits(ctx: Any, query: str, mode: str, limit: int) -> tuple[list[dict[str, Any]], int, bool]:
    hits: list[dict[str, Any]] = []
    scanned = 0
    pattern = re.compile(query) if mode == "regex" else None
    for path in sorted(ctx.project_root.rglob("*")):
        if not path.is_file() or SKIP_DIRS & set(path.relative_to(ctx.project_root).parts):
            continue
        rel = str(path.relative_to(ctx.project_root))
        scanned += 1
        if mode == "glob":
            if fnmatch.fnmatch(rel, query):
                hits.append({"file": rel, "line": None, "text": rel})
        else:
            for number, line in enumerate(path.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
                if (pattern.search(line) if pattern else query in line):
                    hits.append({"file": rel, "line": number, "text": line})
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
    result = api.search(ctx.store_path, query, regex=(mode == "regex"), limit=limit)
    hits = result.get("results", [])
    return {"hits": hits, "scope": scope(len(hits), complete=len(hits) < limit, truncated=len(hits) >= limit)}
