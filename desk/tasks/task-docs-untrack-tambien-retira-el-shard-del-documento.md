---
sldb:
  by: agent
  at: '2026-12-14T20:44:20Z'
  authority: generated
  via: create_document
id: task-docs-untrack-tambien-retira-el-shard-del-documento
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

# docs untrack también retira el shard del documento

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Nota desk/inbox/20261211-124653 (antonia-lab): sldb docs untrack solo saca el documento del índice; su shard en .sldb/core/documents/<Modelo>/<doc>.yaml queda y tras stores rebuild-index vuelve como store/missing.

## Scope

_State what is in scope and what is out of scope._

src/sldb (docs untrack), test con un store sintético.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/store

## Done When

_Name the observable condition that makes the task complete._

Tras docs untrack y stores rebuild-index el documento no reaparece ni sale como missing
