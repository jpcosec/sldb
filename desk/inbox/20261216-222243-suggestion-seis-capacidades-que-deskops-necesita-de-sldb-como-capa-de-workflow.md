---
sldb:
  by: agent
  at: '2026-12-17T01:22:50Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: deskops
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-16T22:22:43'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Seis capacidades que deskops necesita de sldb como capa de workflow

_Describe the incoming message with enough evidence to triage._

deskops redefinió su rol el 2026-12-16 (decisión de JP): es la capa de orquestación y workflow; el conocimiento estable pasa a specIR. Desde ese rol, esto es lo que necesita de sldb y hoy no existe o no alcanza. Detalle y estado verificado: deskops docs/reconstruccion/codigo.md (sección 'Lo nuevo que deskops necesita de sldb') y plataforma.md (las 14 capacidades).

1. Stream de eventos de escritura: crear, cambiar, borrar, y el cambio de estado de un ancla. Decidido el 14-12 en write-event-stream.md y sin construir. Sin eso, nadie se entera de que llegó una nota al inbox ni de que un agente cambió una tarea.
2. Hooks declarados por modelo, para crear, cambiar de estado y borrar. Hoy solo existen los attributes.hooks de una transición, y los corre deskops. JP decidió que declarar un tipo de documento declara sus hooks (por ejemplo, una nota que llega al inbox dispara un triage, un test o un lint).
3. Predicados sobre el actor en el lenguaje de reglas: 'solo el dueño acepta una decisión', 'el tester no es el ejecutor'. take_transition ya recibe actor; no encontré predicado de actor en rules-language.md.
4. Reanclado: un ancla que se reubica cuando el texto se edita, y su cambio de estado (intact, changed, lost) como evento. JP decidió que el anclaje sirve para detectar mutaciones, no solo para documentar.
5. Borrado declarado como operación genérica: borrar un documento con razón y referencias, rastreable en git. Regla de JP: todo documento de ejecución termina borrado y no hay legacy. Hoy deskops lo hace por su cuenta con desk/retirements.jsonl.
6. Evidencia como documento: qué se vio y qué comando corrió (evidence-model-family.md, sin decidir).

Además, deskops va a empezar a usar lo que sldb ya tiene: la procedencia en cada escritura (sldb.by/at/via/authority), el actor de take_transition, create_model y __inherits__ para declarar tipos como datos, y __authority__ para marcar la clase de documento (declaración, ejecución, generado).
