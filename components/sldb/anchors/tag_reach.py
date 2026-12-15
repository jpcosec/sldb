"""What a tag reaches in the semantic DAG: itself, everything below it, and the equivalents."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.api.stores.open_store import open_store
from sldb.store.io import load_semantic_dag
from sldb.store.semantic_dag_graph import under


def tag_reach(dag_or_store: Any, tag: str) -> set[str]:
    """`tag`, every tag below it, and what is equivalent to any of those (to a fixpoint).

    The first argument is a DAG (as `load_semantic_dag` returns) or a store (`str`, `Path` or
    None, opened read-only): with a store, its DAG is read from the index and no document body
    is opened.
    """
    dag = dag_or_store if hasattr(dag_or_store, "nodes") and hasattr(dag_or_store, "equivalences") else _dag_of(dag_or_store)
    found, todo = set(), [tag]
    while todo:
        t = todo.pop()
        if t not in found:
            found.add(t)
            todo += [*under(dag, t), *_equivalents(dag, t)]
    return found


def _dag_of(store: str | Path | None) -> Any:
    return load_semantic_dag(open_store(store, mode="readonly").store_path)


def _equivalents(dag: Any, tag: str) -> set[str]:
    eq = dag.equivalences
    return {*eq.get(tag, []), *(k for k, v in eq.items() if tag in v)}
