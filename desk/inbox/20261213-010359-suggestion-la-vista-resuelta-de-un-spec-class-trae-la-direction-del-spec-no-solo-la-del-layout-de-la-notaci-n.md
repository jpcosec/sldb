---
sldb:
  by: agent
  at: '2026-12-13T06:01:07Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: specir
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-13T01:03:59'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-13T03:01:06'
# why the note was acknowledged; empty when no reason was given
ack_reason: Pasada a tarea en el desk de sldb
# conversation thread/message the note came from, e.g. #hilo/1234
---

# La vista resuelta de un spec class trae la direction del spec, no solo la del layout de la notación

_Describe the incoming message with enough evidence to triage._

Al pasar el exporte de clase de specIR a la vista resuelta (rama ember/text-exports-rest, 74d4ff4b), la dirección sale del layout de la notación (TB) porque la vista no trae data.direction del spec (por ejemplo LR). Pedido: que la vista resuelta lleve la direction que declara el spec cuando existe, por encima de la de la notación (o como campo aparte para que el exportador elija).
