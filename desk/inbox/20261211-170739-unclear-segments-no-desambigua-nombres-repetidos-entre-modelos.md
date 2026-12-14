---
# unclear | suggestion | alert
kind: unclear
# e.g., other_repo
sender_project: antonia-lab
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-11T17:07:39'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-14T17:46:28'
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# segments no desambigua nombres repetidos entre modelos

_Describe the incoming message with enough evidence to triage._

sldb serve: GET /document/segments?id=<nombre> devuelve 422 cuando el nombre existe en dos modelos (p.ej. Termino:manual y Servicio:manual, Termino:lint-del-spec y Componente:lint-del-spec) y no acepta Modelo:nombre ni la ruta del archivo para desambiguar; /edges/referrers devuelve [] para algunos términos que sí se enlazan con [texto](../termino/x.md) (enlaces markdown que no cuentan como aristas). Pedido: aceptar Modelo:nombre o path en segments.
