"""API pública de grafo para consultas SPARQL 1.1 de solo lectura y exportación RDF."""

from __future__ import annotations

from typing import Any, Iterable

from sldb.store.graph.backend import OxigraphBackend
from sldb.stores.edge_reading import load_edge_index
from sldb.stores.open_store import open_store


def _oxigraph_for(store: Any, include_linked: bool, exclude_tags: Iterable[str], backend: Any) -> OxigraphBackend:
    store_path = open_store(store, mode="readonly").store_path
    index = load_edge_index(store_path, include_linked, exclude_tags=exclude_tags)
    engine = backend if backend is not None else OxigraphBackend()
    engine.load(index, None)
    return engine


def graph_sparql(store: Any, query: str, *, include_linked: bool = True, exclude_tags: Iterable[str] = (), limit: int | None = None, backend: Any = None) -> dict[str, Any]:
    """Ejecuta una consulta SPARQL 1.1 de solo lectura sobre la proyección RDF del store."""
    return _oxigraph_for(store, include_linked, exclude_tags, backend).sparql(query, limit=limit)


def graph_export_rdf(store: Any, *, fmt: str = "trig", include_linked: bool = True, exclude_tags: Iterable[str] = (), backend: Any = None) -> str:
    """Serializa la proyección RDF del store (`trig`, `nquads`, `turtle`, `nt`)."""
    return _oxigraph_for(store, include_linked, exclude_tags, backend).export_rdf(fmt=fmt)
