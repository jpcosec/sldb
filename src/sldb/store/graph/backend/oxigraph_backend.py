"""Oxigraph implementation of `GraphBackend`: RDF projection + SPARQL 1.1, with networkx for whole-graph `analyze`."""

from __future__ import annotations

from typing import Any

from sldb.store.edge_index.node_ids import bare, kind
from sldb.store.graph.backend.index_view import index_view
from sldb.store.graph.backend.lazy_oxigraph import pyoxigraph
from sldb.store.graph.backend.networkx_backend import NetworkXBackend
from sldb.store.graph.backend.rdf_iris import DEFAULT_STORE, doc_iri, iri_to_export_id
from sldb.store.graph.backend.rdf_projection import document_quads, project_index, serialize_store
from sldb.store.graph.backend.sparql_compiler import compile_predicate, compile_rule
from sldb.store.graph.backend.sparql_exec import run_sparql
from sldb.store.graph.language.predicate_api import as_predicate, findings, node_finding
from sldb.store.graph.language.predicate_ast import top_level_models
from sldb.store.graph.language.predicate_view import node, with_node


def _scan_payload_shapes(index: Any, projection: dict[str, dict[str, Any] | None] | None) -> tuple[frozenset[str], frozenset[str]]:
    list_fields: set[str] = set()
    list_anchors: set[str] = set()
    payloads = list((projection or {}).values())
    if index is not None and projection is None:
        payloads = [n.payload for n in index.nodes.values() if kind(n.id) == "document"]
    for payload in payloads:
        for key, value in (payload or {}).items():
            if isinstance(value, list):
                list_fields.add(key)
                if key.endswith("__anchor_state"):
                    list_anchors.add(key.removesuffix("__anchor_state"))
    return frozenset(list_fields), frozenset(list_anchors)


def _is_pure_model_conjunction(ast: tuple) -> bool:
    if ast[0] == "and":
        return _is_pure_model_conjunction(ast[2]) and _is_pure_model_conjunction(ast[3])
    return ast[0] == "leaf" and ast[2] == "model"


class OxigraphBackend:
    """`GraphBackend` backed by `pyoxigraph` for RDF/SPARQL and `NetworkXBackend` for `analyze`."""

    def __init__(self, store_name: str = DEFAULT_STORE) -> None:
        self._store_name = store_name
        self._index: Any = None
        self._projection: dict[str, dict[str, Any] | None] | None = None
        self._store: Any = None
        self._nx: NetworkXBackend | None = None
        self._list_fields: frozenset[str] = frozenset()
        self._list_anchor_fields: frozenset[str] = frozenset()

    def load(self, index: Any, projection: dict[str, dict[str, Any] | None] | None = None) -> None:
        """Project `index` and `projection` into an in-memory Oxigraph store."""
        self._index = index
        self._projection = projection
        self._list_fields, self._list_anchor_fields = _scan_payload_shapes(index, projection)
        self._store = project_index(index, projection, store_name=self._store_name)
        self._nx = None
        return None

    def analyze(self, op: str, **args: Any) -> Any:
        """Delegate whole-graph algorithms (`path`, `cycles`, `central`, ...) to `NetworkXBackend`."""
        if self._index is None:
            raise RuntimeError("GraphBackend.analyze called before load")
        if self._nx is None:
            self._nx = NetworkXBackend()
            self._nx.load(self._index, self._projection)
        return self._nx.analyze(op, **args)

    def sparql(self, query: str, *, limit: int | None = None) -> dict[str, Any]:
        """Run a read-only SPARQL 1.1 query against the projected RDF store."""
        if self._store is None:
            raise RuntimeError("GraphBackend.sparql called before load")
        return run_sparql(self._store, query, limit=limit)

    def export_rdf(self, fmt: str = "trig") -> str:
        """Serialize the projected RDF store (`trig`, `nquads`, `turtle`, `nt`)."""
        if self._store is None:
            raise RuntimeError("GraphBackend.export_rdf called before load")
        return serialize_store(self._store, fmt=fmt)

    def eval_sparql(self, predicate: Any) -> set[str] | None:
        """Return matching export ids via SPARQL 1.1, or `None` if Python fallback is needed."""
        if self._store is None:
            return None
        query = compile_predicate(predicate, list_fields=self._list_fields, list_anchor_fields=self._list_anchor_fields)
        if query is None:
            return None
        return self._ids_from_query(query)

    def eval_rule_violations(self, subject: str, where: str, condition: str) -> set[str] | None:
        """Return export ids violating a RuleDoc via SPARQL 1.1, or `None` if fallback is needed."""
        if self._store is None:
            return None
        query = compile_rule(subject, where, condition, list_fields=self._list_fields, list_anchor_fields=self._list_anchor_fields)
        if query is None:
            return None
        return self._ids_from_query(query)

    def update_document(
        self,
        export_id: str,
        node_record: Any,
        payload: dict[str, Any] | None,
        out_edges: list[Any],
        *,
        sections: list[Any] = (),
        unresolved: list[Any] = (),
    ) -> None:
        """Incrementally replace one document's named graph inside the Oxigraph store."""
        if self._store is None:
            raise RuntimeError("GraphBackend.update_document called before load")
        ox = pyoxigraph()
        graph = ox.NamedNode(doc_iri(export_id, self._store_name))
        self._store.remove_graph(graph)
        self._store.extend(
            document_quads(export_id, node_record, payload, out_edges, sections=sections, unresolved=unresolved, store_name=self._store_name)
        )

    def remove_document(self, export_id: str) -> None:
        """Incrementally delete one document's named graph from the Oxigraph store."""
        if self._store is None:
            raise RuntimeError("GraphBackend.remove_document called before load")
        ox = pyoxigraph()
        self._store.remove_graph(ox.NamedNode(doc_iri(export_id, self._store_name)))

    def eval(self, predicate: Any, subject: Any = None) -> list[dict[str, Any]]:
        """Evaluate a predicate under `rules-language.md` §4 & §6 using Oxigraph + explanation parity."""
        parsed = as_predicate(predicate)
        view = index_view(self._index, self._projection)
        if subject is not None:
            item = self._subject(view, subject)
            return [node_finding(parsed, with_node(view, item), item)]
        if self._store is not None and _is_pure_model_conjunction(parsed.root):
            matched = self.eval_sparql(parsed)
            if matched is not None:
                return self._family_findings(parsed, view, matched)
        return findings(parsed, view)

    def _family_findings(self, parsed: Any, view: dict[str, Any], matched: set[str]) -> list[dict[str, Any]]:
        allowed = set(view["ids"]())
        bases = top_level_models(parsed.root)
        clause = f"model <= {bases[0]}" if len(bases) == 1 else parsed.text
        out: list[dict[str, Any]] = []
        for export_id in sorted(matched & allowed):
            item = view["node"](export_id)
            model = item["model"] if item is not None else None
            out.append({"node": export_id, "holds": "true", "clause": clause, "seen": {"model": model}})
        return out

    def _ids_from_query(self, query: str) -> set[str]:
        res = run_sparql(self._store, query)
        out: set[str] = set()
        for row in res.get("rows", ()):
            iri = row.get("this")
            if isinstance(iri, str):
                export_id = iri_to_export_id(iri, self._store_name)
                if export_id is not None:
                    out.add(export_id)
        return out

    def _subject(self, view: dict[str, Any], subject: Any) -> dict[str, Any]:
        if isinstance(subject, str):
            return {**(view["node"](subject) or node(subject, None, {})), "payload": self._projected(subject)}
        if isinstance(subject, dict):
            node_id = str(subject.get("id") or subject.get("name") or "")
            known = view["node"](node_id)
            return {**known, "payload": subject} if known is not None else node(node_id, subject.get("model"), subject, subject.get("base_models") or ())
        raise TypeError("el sujeto de eval es un payload (dict) o un export_id (str)")

    def _projected(self, export_id: str) -> dict[str, Any]:
        if self._projection is None or export_id not in self._projection:
            raise ValueError(f"sin proyección para {export_id}")
        return self._projection[export_id] or {}
