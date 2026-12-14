---
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: antonia-lab
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-11T12:46:53'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-14T17:45:49'
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# docs untrack no retira el shard rastreado

_Describe the incoming message with enough evidence to triage._

sldb docs untrack solo actúa sobre el índice sqlite: el shard rastreado en git (.sldb/core/documents/<Modelo>/<doc>.yaml) queda, y tras stores rebuild-index el documento vuelve como store/missing. Pedido: que docs untrack también retire el shard (o un comando que lo haga). Caso: antonia-lab docs/diseno, Termino:caso, 11-12.
