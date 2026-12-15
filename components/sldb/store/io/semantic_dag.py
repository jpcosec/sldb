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

What such a declaration is (`semantic_dag_declared`) and how the file over it is read,
migrated and written (`declared_dag_file`) are their own modules; this one keeps the
`SemanticDAGIO` name the index IO has always used.
"""

from __future__ import annotations

from pathlib import Path

from sldb.store.io.declared_dag_file import merged_with_declared, sync_declared
from sldb.store.models import SemanticDAG


class SemanticDAGIO:
    """The DAG lives in the SQLite index (`sldb.store.io.load_semantic_dag`); a store without one
    has the empty DAG. The hand-written declarations live in `<store>/semantic_dag.yaml`."""

    @staticmethod
    def load(store_path: Path) -> SemanticDAG:
        return SemanticDAG()

    @staticmethod
    def with_declared(store_path: Path, dag: SemanticDAG) -> SemanticDAG:
        """`dag` (derived, already a copy) with the versioned declarations merged over it."""
        return merged_with_declared(store_path, dag)

    @staticmethod
    def sync_declared(store_path: Path, dag: SemanticDAG) -> None:
        """Rewrite the versioned file from `dag`'s hand-written part; delete it when none is left."""
        sync_declared(store_path, dag)
