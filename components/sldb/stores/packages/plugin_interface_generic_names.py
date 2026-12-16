"""Nombres genéricos de sldb prohibidos en la interfaz de un plugin (plugins.md §6).

Son los sustantivos del vocabulario de sldb (`model`, `document`, `doc_id`,
`payload`) y los verbos de `sldb.api` que escriben documentos: una interfaz de
plugin habla del dominio del plugin (`add_task`, `close_task`), nunca de los
documentos, modelos o lotes genéricos de sldb, que quedan debajo de la interfaz.
"""

from __future__ import annotations

GENERIC_NAMES = frozenset({"model", "document", "doc_id", "payload"})

DOCUMENT_WRITE_VERBS = frozenset({
    "create_document", "delete_document", "save_document_payload",
    "track_document_file", "untrack_document", "replace_text",
    "apply_batch", "transaction", "undo_batches", "move_path",
    "mark_document_stale", "rebuild_edges", "rewrite_references",
})

FORBIDDEN_NAMES = GENERIC_NAMES | DOCUMENT_WRITE_VERBS
