---
sldb:
  by: agent
  at: '2026-12-12T10:14:36Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: graph_ui
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-12T07:13:10'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-12T07:14:31'
# why the note was acknowledged; empty when no reason was given
ack_reason: 'Pasa a tarea: sldb.api.store_exists'
# conversation thread/message the note came from, e.g. #hilo/1234
---

# sldb.api: operación pública para saber si una ruta es un store (sin exigir el índice)

_Describe the incoming message with enough evidence to triage._

sldb.api expone store_is_prepared (declarado + índice construido), pero ninguna operación pública para preguntar si una ruta es un store sin exigir el índice construido. graph_ui necesita esa señal débil (un store recién clonado tiene store.yaml y no el índice derivado) y hoy la centraliza mirando store.yaml en un único helper (is_sldb_store en frontends/mindmap/sldb_adapter.py, graph_ui bed1d4a). Pedido: una operación pública tipo store_exists/is_store(path) en sldb.api (internamente ya existe sldb.store.layout.store_exists) para dejar de depender de un nombre de archivo.
