"""Lazy import of `pyoxigraph` so stores configured with `networkx` do not pay for it."""

from __future__ import annotations

from typing import Any


def pyoxigraph() -> Any:
    """Return the `pyoxigraph` module or raise a clear install instruction."""
    try:
        import pyoxigraph as ox
    except ImportError as exc:
        raise ImportError(
            "graph_backend 'oxigraph' requires pyoxigraph; install with `pip install 'structuredLanguageDB[rdf]'`"
        ) from exc
    return ox
