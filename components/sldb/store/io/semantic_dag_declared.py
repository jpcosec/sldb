"""The hand-written part of the semantic DAG, as data: what a person declared (parents no
tag name implies, and equivalences), in either shape it has been written in
(`{parents, equivalences}` now, a whole DAG before the SQLite index)."""

from __future__ import annotations

from sldb.store.models import SemanticDAG
from sldb.store.models.semantic_node import SemanticNode


def prefix_parent(tag: str) -> str | None:
    """The parent `tag`'s own name gives it (`a.b.c` -> `a.b`); None for a root."""
    head, dot, _ = tag.rpartition(".")
    return head if dot else None


def hand_of(dag: SemanticDAG) -> SemanticDAG:
    """Only what a person declared: parents no tag name implies, and the equivalences."""
    nodes = []
    for node in dag.nodes:
        mine = sorted(p for p in node.parents if p != prefix_parent(node.id))
        if mine:
            nodes.append(SemanticNode(id=node.id, parents=mine))
    equivalences = {k: sorted(v) for k, v in sorted(dag.equivalences.items()) if v}
    return SemanticDAG(nodes=nodes, equivalences=equivalences)


def hand_from_data(data: object) -> SemanticDAG:
    """The hand-written part of a declared file's data, in either shape."""
    if not isinstance(data, dict):
        return SemanticDAG()
    dag = SemanticDAG()
    _add_parents(dag, data)
    _add_nodes(dag, data)
    _add_equivalences(dag, data)
    return hand_of(dag)


def _add_parents(dag: SemanticDAG, data: dict) -> None:
    """The `{parents, equivalences}` shape's parents."""
    for child, parents in (data.get("parents") or {}).items():
        if isinstance(parents, list):
            dag.nodes.append(SemanticNode(id=str(child), parents=[str(p) for p in parents]))


def _add_nodes(dag: SemanticDAG, data: dict) -> None:
    """The whole-DAG shape's nodes."""
    for node in data.get("nodes") or []:
        if isinstance(node, dict) and node.get("id"):
            dag.nodes.append(SemanticNode(id=str(node["id"]), parents=[str(p) for p in node.get("parents") or []]))


def _add_equivalences(dag: SemanticDAG, data: dict) -> None:
    """The equivalences, in either shape."""
    for local, globals_ in (data.get("equivalences") or {}).items():
        if isinstance(globals_, list):
            dag.equivalences[str(local)] = [str(g) for g in globals_]


def merge_declared(dag: SemanticDAG, declared: SemanticDAG) -> None:
    """The declared parents and equivalences over `dag` (already a copy), creating nodes."""
    _merge_nodes(dag, declared)
    _merge_equivalences(dag, declared)


def _merge_nodes(dag: SemanticDAG, declared: SemanticDAG) -> None:
    by_id = {n.id: n for n in dag.nodes}
    for node in declared.nodes:
        mine = by_id.setdefault(node.id, SemanticNode(id=node.id))
        mine.parents = sorted({*mine.parents, *node.parents})
        for parent in node.parents:
            by_id.setdefault(parent, SemanticNode(id=parent))
    dag.nodes = sorted(by_id.values(), key=lambda n: n.id)


def _merge_equivalences(dag: SemanticDAG, declared: SemanticDAG) -> None:
    """The declared equivalences over `dag`'s, merged per local tag."""
    for local, globals_ in declared.equivalences.items():
        dag.equivalences[local] = sorted({*dag.equivalences.get(local, []), *globals_})


def union_dags(a: SemanticDAG, b: SemanticDAG) -> SemanticDAG:
    """`a` and `b` together: parents and equivalences merged and sorted."""
    return SemanticDAG(nodes=_merged_nodes(a, b), equivalences=_merged_equivalences(a, b))


def _merged_nodes(a: SemanticDAG, b: SemanticDAG) -> list[SemanticNode]:
    """Every node's parents across `a` and `b`, by node id."""
    parents: dict[str, set[str]] = {}
    for node in [*a.nodes, *b.nodes]:
        parents.setdefault(node.id, set()).update(node.parents)
    return [SemanticNode(id=k, parents=sorted(v)) for k, v in sorted(parents.items())]


def _merged_equivalences(a: SemanticDAG, b: SemanticDAG) -> dict[str, list[str]]:
    """Every equivalence's targets across `a` and `b`, by local tag."""
    equivalences: dict[str, set[str]] = {}
    for source in (a.equivalences, b.equivalences):
        for local, globals_ in source.items():
            equivalences.setdefault(local, set()).update(globals_)
    return {k: sorted(v) for k, v in sorted(equivalences.items())}


def data_of(declared: SemanticDAG) -> dict:
    """A declared DAG as its file's `{parents, equivalences}` data."""
    data: dict = {}
    if declared.nodes:
        data["parents"] = {n.id: list(n.parents) for n in declared.nodes}
    if declared.equivalences:
        data["equivalences"] = {k: list(v) for k, v in declared.equivalences.items()}
    return data
