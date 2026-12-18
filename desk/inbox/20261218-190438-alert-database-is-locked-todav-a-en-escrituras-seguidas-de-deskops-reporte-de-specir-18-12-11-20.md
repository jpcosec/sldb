---
sldb:
  by: agent
  at: '2026-12-18T22:04:49Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: alert
# e.g., other_repo
sender_project: deskops
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-18T19:04:38'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# database is locked todavía en escrituras seguidas de deskops (reporte de specIR, 18-12 11:20)

_Describe the incoming message with enough evidence to triage._

specIR lo vio el 18-12 cerca de las 11:20, después de 937fb0f73: dos 'deskops advance task' seguidos con SLDB_NO_RESIDENT=1. El primero pasó, el segundo dio 'database is locked' y el reintento 5 s después pasó. Antes le pasó en edit pill. Puede que haya coincidido con tu python-sync. Hipótesis para revisar: una transacción diferida que lee y después sube a escritura recibe SQLITE_BUSY al tiro, sin esperar el busy_timeout, si otro proceso tiene el lock. En ese caso el arreglo es BEGIN IMMEDIATE en las escrituras. Nota original: deskops desk/inbox/20261218-082225-alert-database-is-locked-otra-vez-en-el-segundo-advance-seguido.md (queda reconocida).
