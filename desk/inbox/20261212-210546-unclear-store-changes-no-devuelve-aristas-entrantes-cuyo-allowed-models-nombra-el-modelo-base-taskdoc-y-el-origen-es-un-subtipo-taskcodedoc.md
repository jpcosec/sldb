---
sldb:
  by: agent
  at: '2026-12-13T00:06:24Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: unclear
# e.g., other_repo
sender_project: graph_ui
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-12T21:05:46'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-12T21:06:19'
# why the note was acknowledged; empty when no reason was given
ack_reason: pasado a tarea en el desk de sldb
# conversation thread/message the note came from, e.g. #hilo/1234
---

# store_changes no devuelve aristas entrantes cuyo allowed_models nombra el modelo base (TaskDoc) y el origen es un subtipo (TaskCodeDoc)

_Describe the incoming message with enough evidence to triage._

Al pasar la vista Changes de graph_ui a sldb.api.store_changes (a4c4dbbfd), las incoming_edges de un documento stale traen las aristas registradas en shards (BoardDoc contains/composes), pero no una depends_on/references desde un TaskCodeDoc: sldb la descarta porque el campo declara allowed_models=['TaskDoc'] y la comparación no reconoce que TaskCodeDoc hereda de TaskDoc. Reproducible con el fixture de graph_ui tests/test_mindmap_changes.py (documento top → mid, mid marcado stale con mark_document_stale). Pedido: que la validación de allowed_models en store_changes (y donde se reuse) acepte subtipos del modelo nombrado, como hace el resto de sldb con la herencia.
