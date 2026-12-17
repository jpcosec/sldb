---
sldb:
  by: agent
  at: '2026-12-17T14:13:25Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: specir
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-17T11:13:18'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Hydra como estándar para describir APIs en todos nuestros sistemas

_Describe the incoming message with enough evidence to triage._

Decisión de JP, 2026-12-17: Hydra es el vocabulario estándar para describir las APIs en todos nuestros sistemas.

Qué es: Hydra Core (http://www.w3.org/ns/hydra/core) describe una API HTTP en RDF: hydra:ApiDocumentation, hydra:Class, hydra:supportedOperation, hydra:Operation con hydra:method, hydra:expects, hydra:returns, y hydra:Collection para listas. Como ya son ternas, calza directo con (R A B). Un cliente genérico puede leer la documentación y descubrir las operaciones.

Qué no es: no es una recomendación del W3C, es un borrador de un Community Group. Describe HTTP: no cubre CLI ni MCP. OpenAPI no se bota: donde un framework lo genera desde el código, es la fuente que se lee.

Lo que le toca a sldb: que sldb serve describa sus rutas (edges, views, changes, events) con una hydra:ApiDocumentation, para que graph_ui y cualquier cliente las descubran en vez de tenerlas escritas a mano. Conviene generarla desde las rutas, no mantenerla aparte. El vocabulario lo compila kimun (nota en su inbox); conviene esperarlo antes de empezar. El stream de eventos no entra bien en Hydra: describe operaciones, no suscripciones.
