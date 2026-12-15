"""Declared CORS origins for `sldb serve`: only what was declared is admitted.

An origin is declared with `--cors-origin` (repeatable) or in the store's
`store.yaml` (`cors_origins:` list, or nested under `serve:`). With nothing
declared, no origin is admitted and no CORS header is sent. The legacy
`--cors` flag still admits every origin (`*`) for existing callers.
"""

from __future__ import annotations

from collections.abc import Sequence
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from typing import Any

CorsSetting = bool | str | Sequence[str] | None


def normalize_origins(setting: CorsSetting) -> tuple[str, ...]:
    """A CORS setting as declared origins: `True` (legacy) is `*`, text is one origin."""
    if setting is True:
        return ("*",)
    if not setting:
        return ()
    if isinstance(setting, str):
        return (setting,)
    return tuple(str(origin) for origin in setting if origin)


def _as_origins(value: Any) -> tuple[str, ...]:
    if isinstance(value, str):
        return (value,) if value else ()
    if isinstance(value, (list, tuple)):
        return tuple(str(v) for v in value if v)
    return ()


def declared_in_store(store_path: Path) -> tuple[str, ...]:
    """The origins `store.yaml` declares (`cors_origins`, or under `serve:`); none if absent."""
    path = Path(store_path) / "store.yaml"
    if not path.is_file():
        return ()
    import yaml

    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict):
        return ()
    serve = data.get("serve") if isinstance(data.get("serve"), dict) else {}
    return _as_origins(data.get("cors_origins")) + _as_origins(serve.get("cors_origins"))


def resolve_cors_origins(store_path: Path, cli_origins: CorsSetting = None, legacy: bool = False) -> tuple[str, ...]:
    """Every declared origin: the CLI's, the store's, and `*` when the legacy flag is on."""
    if legacy:
        return ("*",)
    declared = normalize_origins(cli_origins) + declared_in_store(store_path)
    return tuple(dict.fromkeys(declared))


def allowed_origin(handler: BaseHTTPRequestHandler, cors: CorsSetting) -> str | None:
    """The `Access-Control-Allow-Origin` value for this request, or None when not admitted."""
    origins = normalize_origins(cors)
    if not origins:
        return None
    if "*" in origins:
        return "*"
    origin = handler.headers.get("Origin")
    return origin if origin in origins else None
