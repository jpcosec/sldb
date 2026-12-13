---
sldb:
  by: agent
  at: '2026-12-13T06:00:56Z'
  authority: generated
  via: create_document
id: task-la-vista-resuelta-de-un-spec-trae-la-direction-que-declara-el-spec-por-encima-de-la-de-la-notacion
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

# La vista resuelta de un spec trae la direction que declara el spec por encima de la de la notación

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Que resolve_view lleve data.direction del spec cuando existe, por encima de la dirección del layout de la notación.

## Scope

_State what is in scope and what is out of scope._

Entra: resolve_view y su layout. No entra: los exportadores de specIR.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/api/notations (resolve_view)

## Validation

_List the checks required before this task can close._

- Test de vista resuelta con y sin direction en el spec

## Done When

_Name the observable condition that makes the task complete._

Un spec class con data.direction LR resuelve con dirección LR aunque la notación diga TB; sin direction en el spec queda la de la notación.
