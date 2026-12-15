---
sldb:
  by: agent
  at: '2026-12-15T01:45:08Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: graph_ui
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-14T22:43:39'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-14T22:45:05'
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# sldb.api distingue store no encontrado y no preparado sin comparar el texto del error

_Describe the incoming message with enough evidence to triage._

graph_ui traduce SLDBStoreError a 503 comparando el texto ('store not prepared' en cinco lugares: persistence.py, workspace_explorer.py, workspace_marks.py, views_routes.py, workspace_core.py), y 'store not found' (read_store.py:63/91) se le escapa como 500. Las constantes NOT_FOUND/NOT_PREPARED viven en sldb.api.stores.read_store y sldb.api no las exporta. Pedido: subclases públicas de SLDBStoreError (StoreNotFoundError, StoreNotPreparedError) exportadas en sldb.api, o como mínimo NOT_FOUND/NOT_PREPARED en sldb.api. graph_ui mientras tanto concentra la traducción en una sola función.
