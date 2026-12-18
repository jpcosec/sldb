"""Texts this process already proved to round-trip under a model, so a second check of the same
text is free: a selfdoc plan renders and re-extracts each symbol, and tracking it ran the same
round-trip again per document (a third of a sync of thousands of symbols)."""

from __future__ import annotations

import hashlib

from sldb.ports.bounded_cache import BoundedCache
from sldb.ports.process_caches import register_process_cache

_PROVEN = register_process_cache("runtime.roundtrip_attest._PROVEN", BoundedCache(max_entries=65536))


def _key(model_type: type, text: str) -> tuple[str, str]:
    return f"{model_type.__module__}:{model_type.__qualname__}", hashlib.sha256(text.encode("utf-8")).hexdigest()


def attest(model_type: type, text: str) -> None:
    """`text` round-trips under `model_type`: its caller just checked it."""
    _PROVEN[_key(model_type, text)] = True


def proven(model_type: type, text: str) -> bool:
    return _key(model_type, text) in _PROVEN
