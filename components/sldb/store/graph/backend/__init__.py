"""The store-side seam: backend names, and the networkx factory that builds one.

A store package cannot import `sldb.api`; resolving a store's `.sldb/store.yaml` therefore
lives above, in `sldb.edges.graph.analyze.backend_for`, which reads the declaration and passes
the name here. See `docs/architecture/graph-backend.md`.
"""

from __future__ import annotations

from sldb.store.graph.backend.networkx_backend import NetworkXBackend
from sldb.store.graph.backend.oxigraph_backend import OxigraphBackend
from sldb.store.graph.backend.protocol import GraphBackend

DEFAULT_BACKEND = "networkx"
ADMITTED_BACKENDS = (DEFAULT_BACKEND, "oxigraph")


def make_backend(name: str) -> GraphBackend:
    """Build the backend named by `graph_backend` (`networkx` or `oxigraph`)."""
    if name == DEFAULT_BACKEND:
        return NetworkXBackend()
    if name == "oxigraph":
        return OxigraphBackend()
    raise ValueError(f'graph_backend {name} no admitido; admitidos: ["networkx", "oxigraph"]')


__all__ = [
    "ADMITTED_BACKENDS",
    "DEFAULT_BACKEND",
    "GraphBackend",
    "NetworkXBackend",
    "OxigraphBackend",
    "make_backend",
]
