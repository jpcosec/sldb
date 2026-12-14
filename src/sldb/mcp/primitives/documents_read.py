"""Read one document: shared document helpers and `documents_read`."""

from __future__ import annotations

from typing import Any
import sldb.api as api

from .envelope import doc_ref, export_id, rejected, scope, slash, usage


def doc_exists(ctx: Any, doc: tuple[str, str]) -> bool:
    return bool(api.select_documents(ctx.store_path, {"ref": export_id(doc)}))


def doc_version(ctx: Any, doc: tuple[str, str]) -> str | None:
    return api.serialize_document(api.runtime_document(ctx.store_path, None, slash(doc)))["version"]


def guard_fields(request: dict[str, Any]) -> dict[str, Any]:
    out = {}
    if request.get("expected_version") is not None:
        out["expected_version"] = request["expected_version"]
    if request.get("expected_hash") is not None:
        out["expected_source_hash"] = request["expected_hash"]
    elif request.get("expected_source_hash") is not None:
        out["expected_source_hash"] = request["expected_source_hash"]
    return out


def read_payload(ctx: Any, doc: tuple[str, str]) -> dict[str, Any]:
    return dict(api.runtime_document(ctx.store_path, None, slash(doc)).payload)


def _part_values(doc: tuple[str, str], payload: dict[str, Any], parts: list[str]) -> dict[str, Any]:
    values = {}
    for part in parts:
        try:
            values[part] = api.deep_get(payload, part)
        except Exception as error:
            raise rejected(f"{export_id(doc)} has no part {part!r}: {error}", {"doc": export_id(doc), "part": part}) from error
    return values


def _payload_result(ctx: Any, doc: tuple[str, str], payload: dict[str, Any], fmt: str, parts: list[str]) -> dict[str, Any]:
    if not parts or parts == ["fields"]:
        return {"doc": export_id(doc), "format": fmt, "payload": payload, "scope": scope(1)}
    return {"doc": export_id(doc), "format": fmt, "parts": _part_values(doc, payload, parts), "scope": scope(1)}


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
    return _payload_result(ctx, doc, read_payload(ctx, doc), fmt, request.get("parts") or [])
