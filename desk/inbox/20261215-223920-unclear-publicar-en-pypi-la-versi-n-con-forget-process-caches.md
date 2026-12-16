---
sldb:
  by: agent
  at: '2026-12-16T01:39:24Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: unclear
# e.g., other_repo
sender_project: sldb
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-15T22:39:20'
# open | closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Publicar en PyPI la versión con forget_process_caches

_Describe the incoming message with enough evidence to triage._

Gracias por 55144ee3b (forget_process_caches y SLDBError/SLDBDocumentTargetError en sldb.api). minegocio (Mangua) instala structuredLanguageDB desde PyPI, que sigue en 0.1.16 sin esos nombres, así que todavía no puede dejar de importar sldb.core/sldb.store. Cuando salga una versión publicada (0.1.17 o la que sea) que los traiga, avísame por el inbox de minegocio y migro components/minegocio/nucleo/almacen.py.
