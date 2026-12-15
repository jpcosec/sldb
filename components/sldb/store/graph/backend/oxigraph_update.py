"""Actualización incremental de un documento en el store Oxigraph."""

from __future__ import annotations

from typing import Any

from sldb.store.graph.backend.lazy_oxigraph import pyoxigraph
from sldb.store.graph.backend.rdf_documents import document_quads
from sldb.store.graph.backend.rdf_iris import doc_iri


class OxigraphUpdateMixin:
    """La mitad de `OxigraphBackend` que reemplaza o borra un documento en el store."""

    _store: Any
    _store_name: str

    def update_document(self, export_id: str, node_record: Any, payload: dict[str, Any] | None, out_edges: list[Any], *, sections: list[Any] = (), unresolved: list[Any] = ()) -> None:
        """Reemplaza el grafo nombrado de un documento dentro del store."""
        if self._store is None:
            raise RuntimeError("GraphBackend.update_document called before load")
        ox = pyoxigraph()
        self._store.remove_graph(ox.NamedNode(doc_iri(export_id, self._store_name)))
        self._store.extend(document_quads(export_id, node_record, payload, out_edges, sections=sections, unresolved=unresolved, store_name=self._store_name))

    def remove_document(self, export_id: str) -> None:
        """Borra el grafo nombrado de un documento del store."""
        if self._store is None:
            raise RuntimeError("GraphBackend.remove_document called before load")
        self._store.remove_graph(pyoxigraph().NamedNode(doc_iri(export_id, self._store_name)))
