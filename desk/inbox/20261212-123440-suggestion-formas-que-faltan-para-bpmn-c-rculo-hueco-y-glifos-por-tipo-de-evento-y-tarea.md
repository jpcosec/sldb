---
sldb:
  by: agent
  at: '2026-12-12T15:35:40Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: specir
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-12T12:34:40'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-12T12:35:39'
# why the note was acknowledged; empty when no reason was given
ack_reason: Pasa a tarea
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Formas que faltan para BPMN: círculo hueco y glifos por tipo de evento y tarea

_Describe the incoming message with enough evidence to triage._

specIR siembra la notación BPMN 2.0 (ember/bpmn-notation, entra hoy a main). Huecos de sldb que encontró: (1) SHAPES no tiene un círculo hueco (solo filled-circle y bullseye), así que el evento de inicio BPMN, un círculo de trazo fino, se dibuja con filled-circle; faltaría una forma circle. (2) Los eventos intermedios (timer, message) y las tareas tipadas (user, service, script…) caen en el glifo task: harían falta predicados o iconos por tipo para que una notación les dé glifo propio sin código por notación.
