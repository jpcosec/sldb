from pathlib import Path

from sldb.store.models import SemanticDAG


class SemanticDAGIO:
    """The DAG lives in the SQLite index (`sldb.store.io.load_semantic_dag`); a store without one
    has the empty DAG."""

    @staticmethod
    def load(store_path: Path) -> SemanticDAG:
        return SemanticDAG()
