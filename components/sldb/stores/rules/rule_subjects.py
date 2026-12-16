"""Which rules a store declares, which documents a rule applies to, and how a reference names one.

A rule is a local RuleDoc (or a document of a submodel of it), read from the edge index's
projection, or one of the store that owns a model the store inherits (`linked_rules`; a local
rule of the same name wins). It applies to a document when the document is in the family of
its `subject` and its `where` (if any) holds `true` on it; `false` means it does not apply. A
linked rule applies only to the documents of the models inherited from its store.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.stores.documents.document_payload import runtime_document
from sldb.stores.rules.linked_rules import linked_rules, owned_by
from sldb.stores.rules.rule_graph import reading, rule_graph
from sldb.stores.rules.rule_graph_type import RuleGraph
from sldb.stores.rules.rule_reach import qualified
from sldb.core.exceptions import SLDBDocumentTargetError
from sldb.store.layout import project_root
from sldb.store.edge_index.node_id_reading import kind
from sldb.store.doc_ref_input import doc_ref_of

RULE_MODEL = "RuleDoc"


def rules_of(graph: RuleGraph) -> list[dict[str, Any]]:
    """Every rule of the store: its payload plus `id` (`RuleDoc:name`), `name` and `path`; the
    local ones first, then the linked ones no local rule shadows (with `store`, the alias)."""
    local = [_rule(graph, node) for node in sorted(graph.domain(f"model <= {RULE_MODEL}"))]
    names = {rule["name"] for rule in local}
    return local + [rule for rule in linked_rules(graph.store_path) if rule["name"] not in names]


def applies(graph: RuleGraph, rule: dict[str, Any], node: str) -> tuple[str, str] | None:
    """None when `rule` applies to `node`; else `(reason, detail)`: `subject` and the rule's
    subject (for a linked rule, also when the document's model is not inherited from its
    store), or `where` and the clause of the where that decided it."""
    if graph.holds(rule["subject"], node)["holds"] != "true":
        return "subject", rule["subject"]
    if rule.get("store") and not owned_by(graph, rule["store"], node):
        return "subject", f"{rule['subject']} (models inherited from {rule['store']})"
    found = graph.holds(rule["where"], node) if rule.get("where") else None
    return ("where", found["clause"]) if found is not None and found["holds"] != "true" else None


def resolve_subject(graph: RuleGraph, ref: str, pythonpath: str | None = None) -> str:
    """The export id of the document `ref` names: an export id (`Model:name`, `store:Model:name`)
    of the index, else a name, `Model/name` or path, local or behind `alias:`. An unknown
    reference is sldb's `SLDBDocumentTargetError`."""
    ref = doc_ref_of(ref)
    if kind(ref) is None and graph.semantics(ref):
        return ref
    relation = _relation_subject(graph, ref)
    if relation is not None:
        return relation
    doc = runtime_document(graph.store_path, pythonpath, _relative(graph.store_path, ref))
    prefix = "" if doc.store_name in ("local", "", None) else f"{doc.store_name}:"
    return f"{prefix}{doc.model_name}:{doc.name}"


def subject_in(graph: RuleGraph, ref: str, pythonpath: str | None = None) -> tuple[RuleGraph, str]:
    """`(graph, export id)` of the document `ref` names, as `resolve_subject`; the graph is the
    composed one when the document is not local (`rule_graph.reading`), and is composed before
    resolving an export id `alias:Model:name`, which only the composed index names."""
    if not graph.linked and qualified(ref):
        graph = rule_graph(graph.store_path, True)
    node = resolve_subject(graph, ref, pythonpath)
    return reading(graph, node), node


def _relation_subject(graph: RuleGraph, ref: str) -> str | None:
    """The export id of the authored edge `ref` names (`RelationDoc:name` or `RelationDoc/name`),
    which `check_on_write` accepts as a node though it is no document of the index; None when
    `ref` names no authored edge. An unknown `RelationDoc` reference is the unknown-target
    error, not a linked-store alias."""
    node = ref if ref.startswith("RelationDoc:") else f"RelationDoc:{ref.split('/', 1)[1]}" if ref.startswith("RelationDoc/") else None
    if node is None:
        return ref if ref in graph.relations or _known_relation(graph, ref) else None
    if node in graph.relations or _known_relation(graph, node):
        return node
    raise SLDBDocumentTargetError(f"Unknown document target: {ref}")


def _known_relation(graph: RuleGraph, node: str) -> bool:
    """Whether the graph's view carries an authored edge for `node` (a linked store's, say)."""
    return node.rsplit(":", 2)[-2:-1] == ["RelationDoc"] and bool(graph.payload(node)) if ":" in node else False


def resolve_rule(graph: RuleGraph, ref: str) -> dict[str, Any]:
    """The local rule `ref` names: `RuleDoc:name`, `name` or its path; else the unknown
    document error (`SLDBDocumentTargetError`)."""
    relative = _relative(graph.store_path, ref)
    for rule in rules_of(graph):
        if ref in (rule["id"], rule["name"]) or relative == rule["path"]:
            return rule
    raise SLDBDocumentTargetError(f"Unknown document target: {ref}")


def _rule(graph: RuleGraph, node: str) -> dict[str, Any]:
    known = graph.semantics(node)
    return {**graph.payload(node), "id": node, "name": known.get("name") or node.rsplit(":", 1)[-1], "path": known.get("path", "")}


def _relative(store_path: Path, ref: str) -> str:
    path = Path(ref)
    if not path.is_absolute():
        return ref
    try:
        return path.resolve().relative_to(project_root(store_path).resolve()).as_posix()
    except ValueError:
        return ref
