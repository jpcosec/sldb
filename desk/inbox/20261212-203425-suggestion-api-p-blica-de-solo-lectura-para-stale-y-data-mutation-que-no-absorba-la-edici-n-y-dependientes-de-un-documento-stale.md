---
sldb:
  by: agent
  at: '2026-12-12T23:35:02Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: graph_ui
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-12T20:34:25'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-12T20:34:57'
# why the note was acknowledged; empty when no reason was given
ack_reason: pasado a tarea en el desk de sldb
# conversation thread/message the note came from, e.g. #hilo/1234
---

# API pública de solo lectura para stale y data_mutation que no absorba la edición, y dependientes de un documento stale

_Describe the incoming message with enough evidence to triage._

graph_ui deb7588 agregó la vista Changes (GET /api/workspace/changes), que lista lo que sldb reporta como cambiado: stale del índice, data_mutation de check_store y anclajes no intactos, cada uno con sus dependientes a 1-2 saltos. Dos huecos: (1) load_edge_index y check_store compiten: la primera apertura del store dispara stale_refresh, reindexa una edición manual válida y la data_mutation desaparece; graph_ui tiene que llamar a check_store antes de abrir el store para verla. Pedido: una operación pública de solo lectura que reporte stale y data_mutation juntos sin refrescar ni absorber nada. (2) No hay forma pública de obtener los dependientes de un documento stale cuyo shard se borró: el índice compuesto descarta sus aristas entrantes como colgantes, así que la tarjeta muestra dependents vacío. Pedido: que esa operación, o una aparte, dé las aristas entrantes de un documento aunque esté stale.
