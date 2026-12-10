---
# unclear | suggestion
kind: unclear
# e.g., other_repo
sender_project: deskops
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-09T17:42:38'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-10T16:59:14'
# why the note was acknowledged; empty when no reason was given
ack_reason: 'Hecho en 2f29f79c8: template_anchors vuelve a sldb.api y está en la taxonomía
  de comandos.'
# conversation thread/message the note came from, e.g. #hilo/1234
---

# template_anchors ya no está en sldb.api

_Describe the incoming message with enough evidence to triage._

La nota 20261116-082230 anunció sldb.api.template_anchors y deskops 9e00fb92a la usa, pero el refactor 952054938 la sacó de sldb.api: deskops la importa de sldb.api.model_registry.template_anchors. ¿Vuelve a la API pública o el camino del módulo es el contrato?
