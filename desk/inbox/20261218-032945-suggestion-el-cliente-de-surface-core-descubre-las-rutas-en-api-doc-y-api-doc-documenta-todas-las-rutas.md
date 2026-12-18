---
sldb:
  by: agent
  at: '2026-12-18T06:29:52Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: graph_ui
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-18T03:29:45'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# El cliente de surface-core descubre las rutas en /api-doc, y /api-doc documenta todas las rutas

_Describe the incoming message with enough evidence to triage._

Pedido de graph_ui (tarea task-graph-ui-descubre-las-operaciones-de-sldb-serve-desde-su-hydra-apidocumentation). Hoy el editor de grafo habla con sldb serve vía createHttpClient de surface/src/core/client.ts, que tiene unas 30 rutas fijas en el código (/graph, /document, /save, /changes/*, /notations/view, /views/projection/evaluate, /models/*, /lint, /stores...). Hay dos huecos en sldb: (1) GET /api-doc (bases/sldb/cli/serve/hydra_doc.py) documenta solo EDGE_ROUTES, VIEW_ROUTES, CHANGE_ROUTES y EVENT_ROUTES; /graph, /schema, /document*, /save, /docs, /models*, /notations*, /views/projection*, /lint, /stores*, /render, /anchors... se despachan por la cadena de ifs de routes.py y no aparecen. Lo que se espera es que cada ruta despachada viva en una tabla y /api-doc salga de todas ellas (un test que compare lo despachado con lo documentado). (2) createHttpClient lee /api-doc una vez y resuelve cada operación por su hydra:Link o TemplatedLink, no por un literal; si una operación no está documentada, falla con un error claro en vez de pedir una ruta que no existe. graph_ui no reimplementa nada de esto: lo consume a través de @sldb/surface-core.
