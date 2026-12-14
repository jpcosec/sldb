---
# unclear | suggestion | alert
kind: unclear
# e.g., other_repo
sender_project: antonia-lab
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-11T20:03:05'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-14T17:46:37'
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Incluir una vista o diagrama con ![[ViewDoc:x]] en el texto de un campo

_Describe the incoming message with enough evidence to triage._

Un ![[ViewDoc:<nombre>]] escrito en el texto de un campo (probado con docs update + GET /document/segments) queda literal: ni compose ni segments lo expanden ni dan segmento con fuente o projection. Solo el trait diagram de un campo (rev,diagram•ref) produce projection. Pedido: que ![[ViewDoc:x]] / ![[SpecDoc:x]] en el texto se expanda a un segmento con source y projection, para que una interfaz dibuje el diagrama sin duplicar el hecho.
