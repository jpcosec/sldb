"""Backend Oxigraph: proyección RDF + SPARQL 1.1, con networkx para `analyze`."""

from __future__ import annotations

from typing import Any

from sldb.store.graph.backend.networkx_backend import NetworkXBackend
from sldb.store.graph.backend.oxigraph_eval import OxigraphEvalMixin
from sldb.store.graph.backend.oxigraph_scan import scan_payload_shapes
from sldb.store.graph.backend.oxigraph_update import OxigraphUpdateMixin
from sldb.store.graph.backend.rdf_iris import DEFAULT_STORE
from sldb.store.graph.backend.rdf_projection import project_index, serialize_store
from sldb.store.graph.backend.sparql_exec import run_sparql


class OxigraphBackend(OxigraphEvalMixin, OxigraphUpdateMixin):
    """`GraphBackend` con `pyoxigraph` para RDF/SPARQL y `NetworkXBackend` para `analyze`."""

    def __init__(self, store_name: str = DEFAULT_STORE) -> None:
        self._store_name = store_name
        self._index: Any = None
        self._projection: dict[str, dict[str, Any] | None] | None = None
        self._store: Any = None
        self._nx: NetworkXBackend | None = None
        self._list_fields: frozenset[str] = frozenset()
        self._list_anchor_fields: frozenset[str] = frozenset()

    def load(self, index: Any, projection: dict[str, dict[str, Any] | None] | None = None) -> None:
        """Proyecta el índice (y la proyección) a un store Oxigraph en memoria."""
        self._index = index
        self._projection = projection
        self._list_fields, self._list_anchor_fields = scan_payload_shapes(index, projection)
        self._store = project_index(index, projection, store_name=self._store_name)
        self._nx = None
        return None

    def _networkx(self) -> NetworkXBackend:
        if self._nx is None:
            self._nx = NetworkXBackend()
            self._nx.load(self._index, self._projection)
        return self._nx

    def analyze(self, op: str, **args: Any) -> Any:
        """Delega los algoritmos de grafo completo en `NetworkXBackend`."""
        if self._index is None:
            raise RuntimeError("GraphBackend.analyze called before load")
        return self._networkx().analyze(op, **args)

    def sparql(self, query: str, *, limit: int | None = None) -> dict[str, Any]:
        """Ejecuta una consulta SPARQL 1.1 de solo lectura sobre el store proyectado."""
        if self._store is None:
            raise RuntimeError("GraphBackend.sparql called before load")
        return run_sparql(self._store, query, limit=limit)

    def export_rdf(self, fmt: str = "trig") -> str:
        """Serializa el store proyectado (`trig`, `nquads`, `turtle`, `nt`)."""
        if self._store is None:
            raise RuntimeError("GraphBackend.export_rdf called before load")
        return serialize_store(self._store, fmt=fmt)
