"""Which anchors cover one document, read from the index alone (`anchors_covering`).

Split from `resolve_pointers`, which resolves anchors from a target; this module answers the
inverse question for one document: its own anchor and the anchors that share its tags.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.api.anchors.anchor_docs import MODEL as ANCHOR_MODEL
from sldb.api.anchors.tag_reach import tag_reach
from sldb.api.stores.open_store import open_store
from sldb.core.exceptions import SLDBStoreError
from sldb.store.io import index_documents, load_documents_index, load_semantic_dag, load_store_index
from sldb.store.layout import project_root
from sldb.store.semantic_dag_graph import dag_graph
from sldb.store.semantic_tags import payload_tags


def anchors_covering(store: str | Path | None, document: str) -> list[dict[str, str]]:
    """The `CodeAnchorDoc`s that cover one document, read from the index alone.

    `document` is `Model:id`, as in `anchors_resolve`. An anchor covers it `direct` when the
    document is that anchor itself, and `tag:<t>` when the document carries the tag `t` (a
    payload `tags`/`semantic_tags` entry, declared in the semantic DAG) and the anchor carries
    `t`, a tag below it, or one equivalent to either. Returns `[{doc, via, ref}]` sorted by
    `(doc, via)`; `ref` is the anchor's reference (code or text) as the index projects it (`""`
    when the index carries no projected payload for it) and `source` the file it points at
    (`parse_anchor_ref`; `""` when the ref has no known form). No document body is opened and no model class
    is imported: payloads come from the index projection, with the index entry's semantic
    tags as the fallback when a projection is missing.

    Raises:
        SLDBStoreError: `document` is not `Model:id`, or is not a document of the store.
    """
    model, name = _document_ref(document)
    store_path = open_store(store, mode="readonly").store_path
    dag = load_semantic_dag(store_path)
    mine = _document_tags(store_path, dag, model, name)
    found: dict[tuple[str, str], dict[str, str]] = {}
    for a_model, a_name, _path, _hash, _mtime, _size, a_payload in index_documents.document_payloads(store_path, [ANCHOR_MODEL]):
        for via in _covering_ways(store_path, dag, (model, name), mine, (a_model, a_name, a_payload)):
            ref = str((a_payload or {}).get("ref", ""))
            found.setdefault((f"{a_model}:{a_name}", via), {"doc": f"{a_model}:{a_name}", "via": via, "ref": ref, "source": _source(ref)})
    return [found[key] for key in sorted(found)]


def _document_ref(document: str) -> tuple[str, str]:
    """`Model:id` split in its model and name.

    Raises:
        SLDBStoreError: `document` is not `Model:id`.
    """
    model, sep, name = str(document).partition(":")
    if not sep or not model or not name:
        raise SLDBStoreError(f"anchors_covering takes a document as 'Model:id', got '{document}'.")
    return model, name


def _document_tags(store_path: Path, dag: Any, model: str, name: str) -> set[str]:
    """The document's tags that the semantic DAG declares.

    Raises:
        SLDBStoreError: the document is not in the store.
    """
    row = index_documents.document_payload(store_path, model, name)
    if row is None:
        raise SLDBStoreError(f"Unknown document '{model}:{name}'.")
    return set(_index_tags(store_path, model, name, row[4])) & set(dag_graph(dag).nodes)


def _covering_ways(store_path: Path, dag: Any, document: tuple[str, str], mine: set[str], anchor: tuple[str, str, Any]) -> list[str]:
    """How one anchor covers the document: `direct` when it is the document, else one
    `tag:<t>` for each of the document's tags the anchor reaches through the semantic DAG."""
    a_model, a_name, a_payload = anchor
    if (a_model, a_name) == document:
        return ["direct"]
    a_tags = set(_index_tags(store_path, a_model, a_name, a_payload))
    return [f"tag:{tag}" for tag in sorted(mine) if a_tags & tag_reach(dag, tag)]


def _source(ref: str) -> str:
    from sldb.api.anchors.anchor_ref import parse_anchor_ref

    parsed = parse_anchor_ref(ref)
    return parsed["source"] if parsed else ""


def _index_tags(store_path: Path, model: str, name: str, payload: dict[str, Any] | None) -> list[str]:
    """A document's payload tags as the index carries them: its projected payload when there
    is one, otherwise its index entry's semantic tags."""
    if payload is not None:
        return payload_tags(payload)
    root = project_root(store_path)
    for entry in load_store_index(store_path).models:
        if entry.name == model:
            return [t for d in load_documents_index(root / entry.models_index).documents if d.name == name for t in d.semantic_tags]
    return []
