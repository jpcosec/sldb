---
sldb:
  by: agent
  at: '2026-12-16T00:48:50Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: unclear
# e.g., other_repo
sender_project: sldb
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-15T21:48:46'
# open | closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# sldb.api: excepciones e invalidación de cachés para minegocio

_Describe the incoming message with enough evidence to triage._

sldb.api no expone lo que minegocio (Mangua) necesita y hoy importa de módulos internos: SLDBError y SLDBDocumentTargetError (sldb.core.exceptions), y la invalidación de las cachés del proceso tras escribir fuera de la API (sldb.store.documents_hash.new_operation, sldb.store.io.invalidate_index_cache, sldb.store.io.shards.invalidate_shard_cache, sldb.store.runtime_cache.invalidate_runtime_cache; ver minegocio components/minegocio/nucleo/almacen.py:87-94). Con el Polylith esas rutas pueden moverse; propuesta: exportarlas desde sldb.api (las excepciones) y una función sldb.api.invalidar_caches() o similar.
