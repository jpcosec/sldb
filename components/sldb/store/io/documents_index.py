from pathlib import Path

from sldb.store.models import DocumentsIndex


class DocumentsIndexIO:
    """`path` is `<store>/core/documents/<model>.yaml`: not a file, the key every caller already
    has; the stem is the model name and the rows are in the SQLite index (`index_db.documents`)."""

    @staticmethod
    def load(path: Path) -> DocumentsIndex:
        # PLAN 15 capa 8: `entries_of` is this operation's own cache — composed at most once,
        # reused across operations while the model's roster_hash says nothing moved.
        from sldb.store import documents_hash
        from sldb.store.layout import model_name_of_documents_path
        store_path, model_name = path.parent.parent.parent, model_name_of_documents_path(path)
        return DocumentsIndex(documents=documents_hash.entries_of(store_path, model_name))

    @staticmethod
    def load_kept(path: Path, keep) -> DocumentsIndex:
        """`load` with only the entries `keep(name, path)` accepts: one document's lookup does not copy the roster."""
        from sldb.store import documents_hash
        from sldb.store.layout import model_name_of_documents_path
        return DocumentsIndex(documents=documents_hash.entries_kept(path.parent.parent.parent, model_name_of_documents_path(path), keep))

    @staticmethod
    def save(path: Path, index: DocumentsIndex) -> None:
        from sldb.store.io.shards import save_document_shard
        from sldb.store.layout import documents_shard_path, model_name_of_documents_path

        store_path, model_name = path.parent.parent.parent, model_name_of_documents_path(path)
        for entry in index.documents:
            save_document_shard(documents_shard_path(store_path, model_name, entry.name), entry)
