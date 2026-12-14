---
sldb:
  by: agent
  at: '2026-12-14T19:14:21Z'
  authority: generated
  via: create_document
id: task-una-ruta-de-include-paths-cuyo-archivo-se-borro-sale-del-store-yaml-con-una-operacion-de-sldb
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

# Una ruta de include.paths cuyo archivo se borró sale del store.yaml con una operación de sldb

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

sldb stores build termina con rc=1 y 'missing: 8' en el store de sldb: 8 rutas de desk/inbox y desk/tasks siguen listadas en include.paths de .sldb/store.yaml aunque su archivo se borró (cierres de noviembre). sldb docs untrack no las encuentra porque nunca se indexaron, y stores declare --write reescribe 110 líneas ajenas. Falta una operación que saque de include.paths las rutas inexistentes (o que build --apply lo haga), y aplicarla al store de sldb.

## Scope

_State what is in scope and what is out of scope._

src/sldb (la operación y su test con un store sintético); aplicarla al store de sldb en el mismo cambio.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/store

## Done When

_Name the observable condition that makes the task complete._

Un store sintético con una ruta incluida borrada queda sin ella tras la operación, sin tocar el resto de store.yaml; stores build del store de sldb ya no reporta missing
