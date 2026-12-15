"""Evaluación de predicados y reglas vía SPARQL, con fallback a Python."""

from __future__ import annotations

from typing import Any

from sldb.store.graph.backend.index_view import index_view
from sldb.store.graph.backend.oxigraph_scan import is_pure_model_conjunction
from sldb.store.graph.backend.rdf_iris import iri_to_export_id
from sldb.store.graph.backend.sparql_compiler import compile_predicate, compile_rule
from sldb.store.graph.backend.sparql_exec import run_sparql
from sldb.store.graph.language.predicate_api import as_predicate, findings, node_finding
from sldb.store.graph.language.predicate_ast import top_level_models
from sldb.store.graph.language.predicate_view import node, with_node


class OxigraphEvalMixin:
    """La mitad de `OxigraphBackend` que responde `eval` (SPARQL o fallback)."""

    _store: Any
    _index: Any
    _projection: dict[str, dict[str, Any] | None] | None
    _list_fields: frozenset[str]
    _list_anchor_fields: frozenset[str]
    _store_name: str

    def eval_sparql(self, predicate: Any) -> set[str] | None:
        """Ids que cumplen el predicado vía SPARQL, o `None` si hace falta fallback."""
        if self._store is None:
            return None
        query = compile_predicate(predicate, list_fields=self._list_fields, list_anchor_fields=self._list_anchor_fields)
        return None if query is None else self._ids_from_query(query)

    def eval_rule_violations(self, subject: str, where: str, condition: str) -> set[str] | None:
        """Ids que violan una regla vía SPARQL, o `None` si hace falta fallback."""
        if self._store is None:
            return None
        query = compile_rule(subject, where, condition, list_fields=self._list_fields, list_anchor_fields=self._list_anchor_fields)
        return None if query is None else self._ids_from_query(query)

    def eval(self, predicate: Any, subject: Any = None) -> list[dict[str, Any]]:
        """Evalúa un predicado (reglas §4 y §6): SPARQL para conjunciones de modelo, fallback si no."""
        parsed = as_predicate(predicate)
        view = index_view(self._index, self._projection)
        if subject is not None:
            item = self._subject(view, subject)
            return [node_finding(parsed, with_node(view, item), item)]
        if self._store is not None and is_pure_model_conjunction(parsed.root):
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
            out.append({"node": export_id, "holds": "true", "clause": clause, "seen": {"model": item["model"] if item is not None else None}})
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
