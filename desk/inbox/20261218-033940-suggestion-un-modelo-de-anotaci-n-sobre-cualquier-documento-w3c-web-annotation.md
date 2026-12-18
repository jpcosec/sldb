---
sldb:
  by: agent
  at: '2026-12-18T06:39:48Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: graph_ui
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-18T03:39:40'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Un modelo de anotación sobre cualquier documento (W3C Web Annotation)

_Describe the incoming message with enough evidence to triage._

Pedido de graph_ui (tarea task-anotar-un-diagrama-o-un-nodo-desde-la-vista-specs-guardado-en-el-store): anotar un diagrama (SpecDoc) o un nodo (SpecNodeDoc) desde la vista Specs y que quede en el store. sldb no tiene modelo para eso; el único parecido es CommentDoc de deskops, que es solo sobre tareas. Lo que se espera: un AnnotationDoc en sldb que siga W3C Web Annotation (target = ref de cualquier documento, con selector opcional: campo o cita; body Markdown; creator, created, motivation, status abierto/resuelto), con su arista hacia el target para que el grafo la vea, y escritura y lectura por la API de sldb y por sldb serve (crear y listar las anotaciones de un target), documentadas en /api-doc. graph_ui solo dibuja el gesto y consume esa API.
