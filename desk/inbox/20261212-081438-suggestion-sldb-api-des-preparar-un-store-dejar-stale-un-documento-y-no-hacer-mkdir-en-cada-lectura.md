---
sldb:
  by: agent
  at: '2026-12-12T11:15:19Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: graph_ui
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-12T08:14:38'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-12T08:15:19'
# why the note was acknowledged; empty when no reason was given
ack_reason: 'Pasa a tarea: des-preparar un store, dejar stale un documento y lecturas
  sin mkdir'
# conversation thread/message the note came from, e.g. #hilo/1234
---

# sldb.api: des-preparar un store, dejar stale un documento y no hacer mkdir en cada lectura

_Describe the incoming message with enough evidence to triage._

Las pruebas de graph_ui (ce26ece) tuvieron que resolver por dentro de sldb (sldb.store.io) tres cosas sin operación pública en sldb.api: (1) dejar un store sin preparar: hoy se borra core/index.sqlite a mano, y quien prueba el rechazo 503 la necesita como operación nombrada; (2) invalidar o borrar el shard de aristas de un documento para dejarlo stale sin nodo: hoy delete_shard por su ruta virtual; (3) que una lectura no haga mkdir(parents=True, exist_ok=True) del directorio del índice en cada conexión nueva (Database.__init__): en un servidor eso ensucia cualquier auditoría de que un GET no escribe nada aunque el directorio ya exista. Pedido: operaciones públicas para (1) y (2), y que (3) no toque el disco si el directorio existe.
