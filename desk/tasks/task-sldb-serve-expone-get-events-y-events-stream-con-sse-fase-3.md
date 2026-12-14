---
sldb:
  by: agent
  at: '2026-12-14T18:51:41Z'
  authority: generated
  via: save_document_payload
id: task-sldb-serve-expone-get-events-y-events-stream-con-sse-fase-3
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on:
- task-subscriptiondoc-y-filtro-por-suscripcion-del-stream-de-eventos-fase-2
pills: []
files: []
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# sldb serve expone GET /events y /events/stream con SSE (fase 3)

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Fase 3 de docs/architecture/write-event-stream.md: rutas de sldb serve GET /events?desde=<cursor> (sondeo JSON) y GET /events/stream (SSE con heartbeat y reanudación por Last-Event-ID = cursor).

## Scope

_State what is in scope and what is out of scope._

src/sldb/cli/serve. Depende de las fases 1 y 2.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/test_serve.py

## Done When

_Name the observable condition that makes the task complete._

Test del servidor: una escritura aparece en /events y en el stream SSE; reconectar con Last-Event-ID no repite eventos
