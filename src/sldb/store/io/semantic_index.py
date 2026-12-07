from pathlib import Path

from sldb.store.models import SemanticIndex


def _invert_tags(documents: dict) -> dict[str, list[str]]:
    tags: dict[str, list[str]] = {}
    for name, rec in documents.items():
        for tag in rec.tags:
            tags.setdefault(tag, []).append(name)
    return {t: sorted(d) for t, d in tags.items()}


class SemanticIndexIO:
    @staticmethod
    def load(store_path: Path) -> SemanticIndex:
        """Composed from the per-document `semantic` records of the SQLite index (PLAN 15 capa 5)."""
        from sldb.store.io.shard_compose import compose_semantic_documents

        documents = compose_semantic_documents(store_path)
        return SemanticIndex(tags=_invert_tags(documents), documents=documents)

    @staticmethod
    def save(store_path: Path, index: SemanticIndex) -> None:
        """Writes every document `index` carries (store_init's empty index); the fast write path
        (semantic_doc_contribution) writes one record directly instead."""
        from sldb.store.io.shards import save_semantic_shard
        from sldb.store.layout import semantic_shard_path

        for name, rec in index.documents.items():
            save_semantic_shard(semantic_shard_path(store_path, rec.model, name), rec)
