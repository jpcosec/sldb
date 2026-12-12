"""The semantic DAG's hand-written part, in a versioned file.

The DAG itself lives in the SQLite index (`sldb.store.io.load_semantic_dag`), and everything
in it is derived from the tags — except two declarations a person makes by hand: a parent that
no dotted name implies (`semantic parent add`) and an equivalence (`equivalent add`). Those
lived nowhere else, so a fresh clone (`.sldb/core/` and `.sldb_cache/` are not versioned) lost
them on the rebuild that re-derives the names' own parents.

They now also live in `<store>/semantic_dag.yaml`, beside the versioned `store.yaml`: only the
hand-written parents and the equivalences, never the derived edges. Loading the DAG merges
that file over the derived one, and saving a DAG rewrites the file from the hand-written part
it carries — except an empty DAG (a new store's skeleton), which leaves the file alone, so a
rebuild keeps the declarations while its index is rebuilt underneath them.

A store from before this file keeps its declarations where they were: as a whole-DAG YAML at
the store root (that file *is* this one, in its old shape), as one under `.sldb_cache/`, or as
the hand-written part of the DAG row in the SQLite index. The first load that finds no
declared file reads those once, and writes the declarations to the versioned file.
"""

from pathlib import Path

from sldb.store.io.utils import StoreIOUtils, yaml_dump, yaml_load
from sldb.store.layout import declared_semantic_dag_path, semantic_dag_path
from sldb.store.models import SemanticDAG
from sldb.store.models.semantic_node import SemanticNode

_READ: dict[str, tuple[tuple[int, int, int], SemanticDAG]] = {}


def _prefix_parent(tag: str) -> str | None:
    """The parent `tag`'s own name gives it (`a.b.c` -> `a.b`); None for a root."""
    head, dot, _ = tag.rpartition(".")
    return head if dot else None


def hand_of(dag: SemanticDAG) -> SemanticDAG:
    """Only what a person declared: parents no tag name implies, and the equivalences."""
    nodes = []
    for node in dag.nodes:
        mine = sorted(p for p in node.parents if p != _prefix_parent(node.id))
        if mine:
            nodes.append(SemanticNode(id=node.id, parents=mine))
    equivalences = {k: sorted(v) for k, v in sorted(dag.equivalences.items()) if v}
    return SemanticDAG(nodes=nodes, equivalences=equivalences)


def _hand_from_data(data: object) -> SemanticDAG:
    """The hand-written part of a declared file, in either shape it has been written in:
    `{parents, equivalences}` (what is written now) or a whole DAG `{nodes, equivalences}`
    (the YAML a store kept before the SQLite index). Anything else counts as no declaration."""
    if not isinstance(data, dict):
        return SemanticDAG()
    dag = SemanticDAG()
    for child, parents in (data.get("parents") or {}).items():
        if isinstance(parents, list):
            dag.nodes.append(SemanticNode(id=str(child), parents=[str(p) for p in parents]))
    for node in data.get("nodes") or []:
        if isinstance(node, dict) and node.get("id"):
            dag.nodes.append(SemanticNode(id=str(node["id"]),
                                          parents=[str(p) for p in node.get("parents") or []]))
    for local, globals_ in (data.get("equivalences") or {}).items():
        if isinstance(globals_, list):
            dag.equivalences[str(local)] = [str(g) for g in globals_]
    return hand_of(dag)


def _union(a: SemanticDAG, b: SemanticDAG) -> SemanticDAG:
    parents: dict[str, set[str]] = {}
    for node in [*a.nodes, *b.nodes]:
        parents.setdefault(node.id, set()).update(node.parents)
    equivalences: dict[str, set[str]] = {}
    for source in (a.equivalences, b.equivalences):
        for local, globals_ in source.items():
            equivalences.setdefault(local, set()).update(globals_)
    return SemanticDAG(
        nodes=[SemanticNode(id=k, parents=sorted(v)) for k, v in sorted(parents.items())],
        equivalences={k: sorted(v) for k, v in sorted(equivalences.items())},
    )


def _data_of(declared: SemanticDAG) -> dict:
    data: dict = {}
    if declared.nodes:
        data["parents"] = {n.id: list(n.parents) for n in declared.nodes}
    if declared.equivalences:
        data["equivalences"] = {k: list(v) for k, v in declared.equivalences.items()}
    return data


def _state_of(path: Path) -> tuple[int, int, int] | None:
    try:
        st = path.stat()
    except OSError:
        return None
    return (st.st_ino, st.st_mtime_ns, st.st_size)


class SemanticDAGIO:
    """The DAG lives in the SQLite index (`sldb.store.io.load_semantic_dag`); a store without one
    has the empty DAG. The hand-written declarations live in `<store>/semantic_dag.yaml`."""

    @staticmethod
    def load(store_path: Path) -> SemanticDAG:
        return SemanticDAG()

    @staticmethod
    def with_declared(store_path: Path, dag: SemanticDAG) -> SemanticDAG:
        """`dag` (derived, already a copy) with the versioned declarations merged over it."""
        declared = SemanticDAGIO._declared(store_path, dag)
        by_id = {n.id: n for n in dag.nodes}
        for node in declared.nodes:
            mine = by_id.setdefault(node.id, SemanticNode(id=node.id))
            mine.parents = sorted({*mine.parents, *node.parents})
            for parent in node.parents:
                by_id.setdefault(parent, SemanticNode(id=parent))
        dag.nodes = sorted(by_id.values(), key=lambda n: n.id)
        for local, globals_ in declared.equivalences.items():
            dag.equivalences[local] = sorted({*dag.equivalences.get(local, []), *globals_})
        return dag

    @staticmethod
    def sync_declared(store_path: Path, dag: SemanticDAG) -> None:
        """Rewrite the versioned file from `dag`'s hand-written part; delete it when none is left."""
        declared = hand_of(dag)
        path = declared_semantic_dag_path(store_path)
        if not declared.nodes and not declared.equivalences:
            if path.is_file():
                path.unlink()
                _READ.pop(str(path), None)
            return
        if SemanticDAGIO._read_declared(store_path) == declared:
            return
        SemanticDAGIO._write(store_path, declared)

    @staticmethod
    def _declared(store_path: Path, dag: SemanticDAG) -> SemanticDAG:
        """The versioned declarations; when the file is not there yet, the one-time migration
        from wherever this store kept them before (see the module docstring)."""
        declared = SemanticDAGIO._read_declared(store_path)
        return declared if declared is not None else SemanticDAGIO._migrate_once(store_path, dag)

    @staticmethod
    def _read_declared(store_path: Path) -> SemanticDAG | None:
        """The declared file's hand-written part, parsed once per file state; None when absent."""
        path = declared_semantic_dag_path(store_path)
        state = _state_of(path)
        if state is None:
            return None
        hit = _READ.get(str(path))
        if hit is None or hit[0] != state:
            try:
                found = _hand_from_data(yaml_load(path.read_text(encoding="utf-8")))
            except Exception:
                found = SemanticDAG()
            hit = _READ[str(path)] = (state, found)
        return hit[1]

    @staticmethod
    def _migrate_once(store_path: Path, dag: SemanticDAG) -> SemanticDAG:
        legacy = SemanticDAG()
        cache_file = semantic_dag_path(store_path)
        if cache_file.is_file():
            try:
                legacy = _hand_from_data(yaml_load(cache_file.read_text(encoding="utf-8")))
            except Exception:
                legacy = SemanticDAG()
        declared = _union(legacy, hand_of(dag))
        if (declared.nodes or declared.equivalences) and store_path.is_dir():
            try:
                SemanticDAGIO._write(store_path, declared)
            except OSError:
                pass  # a store read from a read-only place still gets its declarations merged
        return declared

    @staticmethod
    def _write(store_path: Path, declared: SemanticDAG) -> None:
        path = declared_semantic_dag_path(store_path)
        StoreIOUtils._atomic_write(path, yaml_dump(_data_of(declared)))
        state = _state_of(path)
        if state is not None:
            _READ[str(path)] = (state, SemanticDAG.model_validate(declared.model_dump()))
