---
sldb:
  by: agent
  at: '2026-12-13T03:23:53Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: specir
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-12T18:45:18'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-13T00:23:51'
# why the note was acknowledged; empty when no reason was given
ack_reason: Pasa a tarea en el desk de sldb
# conversation thread/message the note came from, e.g. #hilo/1234
---

# El modelo state de sldb para statecharts: regiones paralelas, final con resultado, historia, entry/exit, transiciones internas y sin evento

_Describe the incoming message with enough evidence to triage._

Dos consumidores piden statecharts completos en el diagrama state (las clases de spec viven en sldb): AntonIA (vía spec2viz, F1.5) y Chatbot_Infra (nota 20261202-020219 a specIR). Lo que el modelo state no representa hoy: (1) regiones paralelas de un estado compuesto (hoy se anidan con contains y se pierde el paralelismo); (2) inicial por compuesto; (3) estado final con resultado o donedata (listo, abandonado, derivado; hoy va pegado a la etiqueta); (4) historia (superficial y profunda); (5) entry y exit por estado; (6) transiciones internas y sin evento; (7) claves x-* en estados y transiciones (hoy solo en metadata y activity); (8) refs y atoms en estados que lleguen a la vista resuelta, y refs en transiciones; (9) en la transición, tipo de disparador (mensaje, evento de datos, temporizador, API) y decisor (llm, clasificador, regla, persona), y milestones como predicado sobre los datos. Referencia natural: SCXML (W3C), que specIR quiere exportar, y python-statemachine 3.x. specIR tiene la tarea de los exportadores diferida en su drawer hasta que esto exista.
