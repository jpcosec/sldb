---
sldb:
  by: agent
  at: '2026-12-13T06:01:05Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: unclear
# e.g., other_repo
sender_project: deskops
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-12T00:32:04'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-13T03:01:04'
# why the note was acknowledged; empty when no reason was given
ack_reason: Pasada a tarea en el desk de sldb
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Un worktree de un repo con .sldb fuera de git nace sin store

_Describe the incoming message with enough evidence to triage._

En un repo que ignora .sldb (MEPU, por ejemplo), un git worktree nace sin .sldb: solo el checkout principal tiene store.yaml. deskops promote y message send no encuentran dónde trackear, y sin store=None sldb sube a buscar el store de una carpeta superior. ember propuso en deskops copiar store.yaml desde el checkout principal (rama descartada ember/reap-sldb-untracked, identity.ensure_local_store); no lo integré porque materializar un store es de sldb. Pedido: que sldb resuelva el store de un worktree sin .sldb propio, por la API y la CLI.
