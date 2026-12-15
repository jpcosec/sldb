import logging
from sldb.store.io import load_store_index
from sldb.stores.documents.invalid_document import InvalidDocument
from sldb.stores.open_store import open_store
from sldb.stores.documents.records.search_record import SearchRecord
from .iter_records_helpers import _load_model_sections, _load_runtime_docs, _build_store_records, _process_docs

logger = logging.getLogger(__name__)

def iter_search_records(store_arg: str | None, pythonpath: str | None, include_linked: bool = False, rebuild: bool = False, rejected: list[InvalidDocument] | None = None) -> list[SearchRecord]:
    """Search records of the store, following links when `include_linked`. A federated read
    leaves out a document its model rejects (which would otherwise abort the whole load)
    and adds each one to `rejected` when given, naming its store, path and model; a local
    read still raises on such a document."""
    location = open_store(store_arg)
    store_path, root = location.store_path, location.project_root
    store_index = load_store_index(store_path)
    runtime_docs = _load_runtime_docs(store_path, pythonpath, include_linked, rejected if include_linked else None)
    model_sections = _load_model_sections(store_index, root, rebuild)
    records = _build_store_records(store_path, root, store_index)
    _process_docs(runtime_docs, store_index, model_sections, records)
    return records
