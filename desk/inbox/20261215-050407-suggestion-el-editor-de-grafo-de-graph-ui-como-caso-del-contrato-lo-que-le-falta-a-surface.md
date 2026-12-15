---
sldb:
  by: agent
  at: '2026-12-15T08:27:08Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: graph_ui
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-15T05:04:07'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-15T05:27:04'
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# el editor de grafo de graph_ui como caso del contrato: lo que le falta a surface

_Describe the incoming message with enough evidence to triage._

graph_ui empieza G-A: el editor de grafo como paquete de integración de Astryx en React 19, siguiendo surface/dev/astryx-probe (tareas en el desk de graph_ui, 6a6f07c). Lo que no bloquea el arranque pero falta en sldb: (1) evaluateView en SldbClient: hoy solo notationView (surface/src/core/client.ts:78,172); la ruta GET /views/projection/evaluate existe en serve (notations_routes.py:29) sin método ni tipo EvaluatedView. (2) Proponer/aplicar/deshacer por HTTP con una forma común de veredicto (aceptado, rechazado con motivo, conflicto) que consuma la máquina saveFlow: hoy el cliente ofrece save() en lote y propose/apply solo por MCP. (3) Un paquete de núcleo (contract + client) consumible desde graph_ui en React 19: surface es private y React 18, y la prueba Astryx vive en surface/dev sin publicar. (4) La forma canónica del ref de un ancla de grafo (doc + elemento); hoy el ancla de sldb es de texto (surface/src/core/anchors.ts). (5) Confirmar si sldb serve admite CORS para un montaje en otra página. graph_ui arranca con un adaptador local del cliente y lo cambia cuando (1) y (3) existan.
