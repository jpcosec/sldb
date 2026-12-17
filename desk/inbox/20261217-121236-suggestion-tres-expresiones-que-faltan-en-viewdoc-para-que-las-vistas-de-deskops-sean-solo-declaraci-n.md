---
sldb:
  by: agent
  at: '2026-12-17T15:12:47Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: deskops
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-17T12:12:36'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Tres expresiones que faltan en ViewDoc para que las vistas de deskops sean solo declaración

_Describe the incoming message with enough evidence to triage._

Las vistas de deskops2 (board, task, drawer, inbox) ya corren con run_view, pero siguen con ~650 líneas de Python porque ViewDoc no puede expresar:
1. Gates de una transición: juntar en una sola lista las aristas holding, blocked y waiting de una fila, con una marca holds por arista y ordenadas por un orden declarado de relaciones.
2. Join desde una lista de ids dentro de una fila: hoy within necesita que el padre sea una sección de filas; el board guarda sus fases como lista de mapeos con ids de tareas, y no hay cómo anidar las tareas bajo cada fase.
3. Referencias heredadas: resolver pills y átomos de una tarea incluyendo los heredados (campos __effective) contra las filas de esas secciones; las aristas pills y atoms solo dan los directos.
La evidencia de cierre (que hoy sale de escanear git y archivos) depende del pedido anterior de evidencia como documento.
Con estas tres, deskops borra el Python de forma de las vistas (tarea R6).
