from typing import Any
from sldb.store.io import load_store_index, load_models_index, load_sections_index
from sldb.store.layout import project_root
from sldb.api.documents.invalid_document import InvalidDocument
from sldb.api.stores.open_store import open_store
from .iter_records_helpers import _load_runtime_docs
from .flatten import flatten_payload
from .map_fields import _map_fields_to_sections
from .extract import extract_sections
from sldb.store.source_guard import aggregate_text

def query_field_records(store_arg: str | None, pythonpath: str | None, field_ref: str, include_linked: bool = False, rejected: list[InvalidDocument] | None = None) -> list[dict[str, Any]]:
    """Field rows across the store's documents, following links when `include_linked`: a
    federated read leaves out a document its model rejects and adds each one to `rejected`
    when given (store, path and model); a local read still raises on such a document."""
    location = open_store(store_arg)
    store_path, root = location.store_path, location.project_root
    store_index = load_store_index(store_path)
    docs = _load_runtime_docs(store_path, pythonpath, include_linked, rejected if include_linked else None)
    model_sections = _load_model_sections(store_index, root)
    results = []
    for doc in docs: _process_field_doc(doc, field_ref, model_sections, results)
    return results

def _load_model_sections(store_index, root):
    model_sections = {}
    for model_entry in store_index.models:
        models_idx = load_models_index(root / model_entry.models_index)
        if models_idx.sections_index:
            sections_path = root / models_idx.sections_index
            model_sections[model_entry.name] = load_sections_index(sections_path)
    return model_sections

def _process_field_doc(doc, field_ref, model_sections, results):
    matched_pairs = [(p, v) for p, v in flatten_payload(doc.payload) if p == field_ref or p.endswith(f".{field_ref}")]
    if not matched_pairs: return
    owning_section_map = _get_owning_section_map(doc, model_sections)
    for path, value in matched_pairs:
        results.append({
            "store": doc.store_name, "model": doc.model_name, "doc": doc.name,
            "path": doc.path, "field": path, "value": value, "owning_section": owning_section_map.get(path),
        })

def _get_owning_section_map(doc, model_sections):
    doc_template: str | None = getattr(doc.model_type, "__template__", None)
    if not doc_template: return {}
    sections_idx = model_sections.get(doc.model_name)
    doc_sections = next((ds for ds in sections_idx.documents if ds.doc_name == doc.name), None) if sections_idx else None
    if doc_sections is not None and doc_sections.sections:
        return _map_fields_to_sections(doc_template, doc_sections.sections)
    return _extract_from_path(doc, doc_template)

def _extract_from_path(doc, doc_template):
    root = project_root(doc.store_path)
    if (root / doc.path).exists() and (text := aggregate_text(root, root / doc.path, f"{doc.model_name}:{doc.name}")) is not None:
        return _map_fields_to_sections(doc_template, extract_sections(text))
    return {}
