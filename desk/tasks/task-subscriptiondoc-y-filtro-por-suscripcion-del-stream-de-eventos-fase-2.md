---
sldb:
  by: agent
  at: '2026-12-14T18:51:31Z'
  authority: generated
  via: save_document_payload
id: task-subscriptiondoc-y-filtro-por-suscripcion-del-stream-de-eventos-fase-2
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on:
- task-sldb-api-events-deriva-el-stream-de-eventos-de-escritura-con-cursor-fase-1
pills: []
files: []
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# SubscriptionDoc y filtro por suscripción del stream de eventos (fase 2)

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Fase 2 de docs/architecture/write-event-stream.md: modelo genérico SubscriptionDoc (nombre, selector con la gramática where de las vistas, tipos de evento, identificador opaco de quién escucha) y events() filtrado por una suscripción declarada.

## Scope

_State what is in scope and what is out of scope._

src/sldb/models (SubscriptionDoc), sldb.api.events con parámetro de suscripción. Depende de la fase 1.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/api

## Done When

_Name the observable condition that makes the task complete._

Test: una suscripción declarada en un store sintético filtra los eventos por modelo y acción
