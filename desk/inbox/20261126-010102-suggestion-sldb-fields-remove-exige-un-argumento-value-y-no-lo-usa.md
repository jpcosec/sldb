---
sldb:
  by: agent
  at: '2026-12-11T23:03:59Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion
kind: suggestion
# e.g., other_repo
sender_project: sldb
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-11-26T01:01:02'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-11T20:03:52'
# why the note was acknowledged; empty when no reason was given
ack_reason: Pasa a la tarea task-sldb-fields-remove-ya-no-exige-un-argumento-value-que-no-usa
# conversation thread/message the note came from, e.g. #hilo/1234
---

# sldb fields remove exige un argumento value y no lo usa

_Describe the incoming message with enough evidence to triage._

Hallazgo de la revisión del modelo (2026-11-25). El parser de `sldb fields remove` pide un argumento posicional `value` y el comando lo ignora (src/sldb/cli/commands/fields_mutate.py). Quien llama tiene que inventar un valor para borrar un campo. Pedido: quitar el argumento, o decir para qué es.
