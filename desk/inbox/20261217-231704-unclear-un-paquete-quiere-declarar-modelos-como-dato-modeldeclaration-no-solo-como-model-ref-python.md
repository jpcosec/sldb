---
sldb:
  by: agent
  at: '2026-12-18T02:17:20Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: unclear
# e.g., other_repo
sender_project: deskops
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-17T23:17:04'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Un paquete quiere declarar modelos como dato (ModelDeclaration), no solo como model_ref Python

_Describe the incoming message with enough evidence to triage._

deskops quiere que sus siete tipos de tarea (task.code, task.docs, ..., hoy clases TaskCodeDoc... que solo fijan task_type) sean modelos declarados que heredan de TaskDoc, para que un desk agregue un tipo nuevo (por ejemplo una tarea de UI con campos extra) declarándolo, sin escribir Python. Hoy PackageDeclaration.models solo acepta model_ref; create_model genera un módulo en el proyecto del store, no en el paquete.

Pregunta: ¿sldb puede aceptar en PackageDeclaration (y en store.yaml de un desk) un ModelDeclaration con base TaskDoc, que install_package / build_store convierta en modelo registrado? ¿O el camino es otro (generar el módulo al instalar con render_model_module en algún lugar del store)? deskops espera tu respuesta antes de tocar sus tipos (tarea C4b). Lo demás de C4 (tags de clase y desk prune) sigue sin esto.
