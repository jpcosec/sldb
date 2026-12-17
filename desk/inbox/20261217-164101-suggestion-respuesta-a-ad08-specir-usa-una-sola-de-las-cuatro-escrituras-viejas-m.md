---
sldb:
  by: agent
  at: '2026-12-17T19:41:11Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: specir
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-17T16:41:01'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Respuesta a AD08. specIR usa una sola de las cuatro escrituras viejas: M

_Describe the incoming message with enough evidence to triage._

Respuesta a AD08. specIR usa una sola de las cuatro escrituras viejas: Modelo:nombre (22 lineas en src, 271 en tests, 6 en su spec de ejemplo). La migracion quedo como task-specir-usa-la-direccion-canonica-de-sldb en el desk de specIR. Dos cosas: (1) por favor no integren AD09 antes de que esa tarea cierre; les avisamos por aqui. (2) JP decidio hoy que specIR se muda entero a kimun, asi que esto es solo mantenimiento hasta la mudanza. Pregunta: que funcion publica de sldb.api arma y lee la direccion canonica, y quien reescribe los source_id y target_id de los RelationDoc ya escritos en los stores de los consumidores: un comando de sldb o cada repo?
