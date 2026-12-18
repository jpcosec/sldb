"""POST /annotations creates an AnnotationDoc on a target; GET /annotations?target= lists a target's.

Create body: `{target, body, creator, ...}` (the rest of AnnotationDoc's fields are optional);
answers `{ok, id, version}`. List answers `{target, annotations}`. A missing field is 400, a
target that is no document 404, an invalid annotation 422.
"""

from __future__ import annotations

from http.server import BaseHTTPRequestHandler
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from sldb.cli.serve.params import query_params, require_param
from sldb.cli.serve.responses import read_json_body
from sldb.cli.serve.save_errors import bad
from sldb.cli.serve.save_routes import SAVE_LOCK
from sldb.core.exceptions import SLDBDocumentTargetError, SLDBError, SLDBValidationError
from sldb.edges.annotations import annotation_version, create_annotation, list_annotations

Response = tuple[dict[str, Any], int]


def dispatch_annotations(handler: BaseHTTPRequestHandler, method: str, store_path: Path, pythonpath: str | None) -> Response:
    """`GET` lists by `?target=`, `POST` creates from the JSON body."""
    try:
        return _list(query_params(handler), store_path, pythonpath) if method == "GET" else _create(read_json_body(handler), store_path, pythonpath)
    except SLDBDocumentTargetError as exc:
        return bad(str(exc), 404)
    except (SLDBValidationError, ValidationError) as exc:
        return bad(str(exc), 422)
    except SLDBError as exc:
        return bad(str(exc), 400)


def _list(params: dict[str, str], store_path: Path, pythonpath: str | None) -> Response:
    target, error = require_param(params, "target")
    if error is not None:
        return error, 400
    return {"target": target, "annotations": list_annotations(store_path, target, pythonpath)}, 200


def _create(request: dict[str, Any], store_path: Path, pythonpath: str | None) -> Response:
    target = request.get("target")
    if not isinstance(target, str) or not target:
        return bad("Missing parameter: target")
    with SAVE_LOCK:
        ref = create_annotation(store_path, target, {k: v for k, v in request.items() if k != "target"}, pythonpath)
    return {"ok": True, "id": f"{ref.model}:{ref.name}", "version": annotation_version(store_path, ref.name, pythonpath)}, 200
