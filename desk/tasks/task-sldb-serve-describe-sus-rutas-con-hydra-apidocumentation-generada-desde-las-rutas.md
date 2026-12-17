---
sldb:
  by: agent
  at: '2026-12-17T18:29:37Z'
  authority: generated
  via: create_document
id: task-sldb-serve-describe-sus-rutas-con-hydra-apidocumentation-generada-desde-las-rutas
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on:
- vocabulario Hydra compilado por kimun (nota en su inbox)
pills: []
files: []
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# sldb serve describe sus rutas con hydra:ApiDocumentation generada desde las rutas

## Rationale

_Explain why this task exists or the business driver behind it._

Decision de JP 2026-12-17 (inbox 20261217-111318, de specIR): Hydra es el vocabulario estandar para describir APIs. Conviene generar la documentacion desde las rutas, no mantenerla aparte. Espera el vocabulario que compila kimun.

## Goal

_Describe the concrete result this task must produce._

GET de sldb serve devuelve un ApiDocumentation Hydra generado desde las rutas de edges, views, changes y events

## Scope

_State what is in scope and what is out of scope._

sldb serve

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q test/bases/sldb/mcp

## Done When

_Name the observable condition that makes the task complete._

Un test valida el documento generado contra las rutas y el vocabulario de kimun
