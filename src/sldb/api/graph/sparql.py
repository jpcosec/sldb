"""Public graph API for read-only SPARQL 1.1 queries and RDF export."""

from __future__ import annotations

from typing import Any, Iterable

from sldb.api.edges.edge_reading import load_edge_index
from sldb.api.stores.open_store import open_store
from sldb.store.graph.backend import OxigraphBackend


def _oxigraph_for(store: Any, include_linked: bool, exclude_tags: Iterable[str], backend: Any) -> OxigraphBackend:
    store_path = open_store(store, mode="readonly").store_path
    index = load_edge_index(store_path, include_linked, exclude_tags=exclude_tags)
    engine = backend if backend is not None else OxigraphBackend()
    engine.load(index, None)
    return engine


def graph_sparql(
    store: Any,
    query: str,
    *,
    include_linked: bool = True,
    exclude_tags: Iterable[str] = (),
    limit: int | None = None,
    backend: Any = None,
) -> dict[str, Any]:
    """Run a read-only SPARQL 1.1 query over the RDF projection of `store`."""
    return _oxigraph_for(store, include_linked, exclude_tags, backend).sparql(query, limit=limit)


def graph_export_rdf(
    store: Any,
    *,
    fmt: str = "trig",
    include_linked: bool = True,
    exclude_tags: Iterable[str] = (),
    backend: Any = None,
) -> str:
    """Serialize the RDF projection of `store` (`trig`, `nquads`, `turtle`, or `nt`)."""
    return _oxigraph_for(store, include_linked, exclude_tags, backend).export_rdf(fmt=fmt)
