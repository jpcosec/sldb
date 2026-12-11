---
sldb:
  by: agent
  at: '2026-12-11T02:30:59Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion
kind: suggestion
# e.g., other_repo
sender_project: deskops
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-11-25T14:37:48'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-10T23:30:59'
# why the note was acknowledged; empty when no reason was given
ack_reason: Pasa a la tarea task-stores-check-detecta-y-arregla-rutas-absolutas-de-maquina-en-campos-de-referencia-pedido-c6-de-desko.
# conversation thread/message the note came from, e.g. #hilo/1234
---

# C6: chequeo y arreglo de rutas absolutas en campos de referencia

_Describe the incoming message with enough evidence to triage._

deskops/absolute_paths.py (326 líneas) detecta y reescribe rutas absolutas de máquina en campos de referencia de documentos y las resuelve por el registro de repos. Es genérico: pedido de que sldb lo chequee (stores check) y lo arregle resolviendo por el nombre del store en el catálogo (nodo P04). Plan deskops-plugin-de-sldb (deskops/desk/drawer/plans/deskops-plugin-de-sldb, decisión de JP del 25-11: deskops es un plugin sobre sldb, no una reimplementación).
