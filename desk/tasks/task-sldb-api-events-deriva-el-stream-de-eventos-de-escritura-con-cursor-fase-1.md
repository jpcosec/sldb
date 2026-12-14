---
sldb:
  by: agent
  at: '2026-12-14T18:50:44Z'
  authority: generated
  via: create_document
id: task-sldb-api-events-deriva-el-stream-de-eventos-de-escritura-con-cursor-fase-1
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on: []
pills: []
files: []
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# sldb.api.events deriva el stream de eventos de escritura con cursor (fase 1)

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Fase 1 de docs/architecture/write-event-stream.md (decidida 2026-12-14): sldb.api.events(store, desde=<cursor>) deriva los eventos del write journal, el sello de procedencia y el rango de git desde el cursor, fusionados y deduplicados como recent_writes, con sobre CloudEvents (id/source/type/time/subject/data), campo source (write_journal|provenance|git) y cursor compuesto opaco.

## Scope

_State what is in scope and what is out of scope._

src/sldb/api (nueva función pública events y su módulo), reutilizando la fusión de recent_writes. Sin red, sin SubscriptionDoc, sin serve.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/api

## Done When

_Name the observable condition that makes the task complete._

Un test con un store sintético: escritura por API, edición commiteada a mano y pull simulado aparecen como eventos en orden; pedir desde el cursor devuelto no repite ninguno
