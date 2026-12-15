from pathlib import Path

from sldb.store.models import SectionsIndex


class SectionsIndexIO:
    """`path` is `<store>/runtime/sections/<model>.yaml`: not a file, the key every caller
    already has: three parents up is the store, the stem is the model name, and the rows are
    the model's `sections` records in the SQLite index."""

    @staticmethod
    def load(path: Path) -> SectionsIndex:
        from sldb.store.io.shard_compose import compose_sections_documents
        from sldb.store.layout import model_name_of_sections_path

        store_path, model_name = path.parent.parent.parent, model_name_of_sections_path(path)
        return SectionsIndex(documents=compose_sections_documents(store_path, model_name))

    @staticmethod
    def save(path: Path, index: SectionsIndex) -> None:
        from sldb.store.io.shards import save_sections_shard
        from sldb.store.layout import model_name_of_sections_path, sections_shard_path

        store_path, model_name = path.parent.parent.parent, model_name_of_sections_path(path)
        for doc in index.documents:
            save_sections_shard(sections_shard_path(store_path, model_name, doc.doc_name), doc)
