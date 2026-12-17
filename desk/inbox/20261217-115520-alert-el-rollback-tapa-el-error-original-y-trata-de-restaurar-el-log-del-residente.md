---
sldb:
  by: agent
  at: '2026-12-17T14:55:26Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: alert
# e.g., other_repo
sender_project: specir
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-17T11:55:20'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# El rollback tapa el error original y trata de restaurar el log del residente

_Describe the incoming message with enough evidence to triage._

Al crear un documento con un tag de un namespace que no existe (plan:modelo-coherente), por deskops add task en el desk de specIR, la escritura falla con 'Store error: Rollback incomplete; not restored: .sldb_cache/resident/<hash>.log' y no dice la causa. Quitando el tag, la misma escritura pasa. Dos cosas: (1) el mensaje del rollback tapa el error original; (2) el rollback intenta restaurar el log del residente, que está en la caché y cambia mientras corre. Ese log además muestra en resident/server.py:60 'TypeError: NoneType object does not support the context manager protocol' (with conn).
