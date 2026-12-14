---
sldb:
  by: agent
  at: '2026-12-14T00:50:40Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: unclear
# e.g., other_repo
sender_project: graph_ui
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-13T21:49:30'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-13T21:50:34'
# why the note was acknowledged; empty when no reason was given
ack_reason: 'Pasa a tarea: doc_version refresca el documento editado fuera de la API
  antes de devolver su versión'
# conversation thread/message the note came from, e.g. #hilo/1234
---

# doc_version lee el shard viejo mientras apply_batch barre antes de contrastar expected_version

_Describe the incoming message with enough evidence to triage._

Encontrado en graph_ui (e8-90, rama int/ec). Si un documento cambia fuera de sldb.api (edición cruda del archivo), sldb.api.doc_version(doc) devuelve la versión del shard del índice, que queda vieja hasta que algo abre el store. apply_batch sí abre el store y barre el stale antes de contrastar expected_version, así que un consumidor que calcula expected_version con doc_version y la pasa a apply_batch recibe 409 siempre, aunque reaplique sobre la versión vigente. graph_ui lo rodea llamando a open_store antes de doc_version (workspace_core._open_store_for_guard). Pedido: que doc_version (o una variante) dé la versión vigente después del barrido, o que la guarda use la misma vista que apply_batch, para que el consumidor no tenga que abrir el store a mano.
