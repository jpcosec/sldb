---
sldb:
  by: agent
  at: '2026-12-14T19:22:59Z'
  authority: generated
  via: save_document_payload
id: task-se-borra-la-superficie-vieja-de-sldb-y-cada-consumidor-usa-las-primitivas
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on:
- task-la-cli-nueva-de-sldb-es-un-cliente-fino-del-servidor-de-primitivas
pills: []
files: []
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# Se borra la superficie vieja de sldb y cada consumidor usa las primitivas

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Paso 9 (3/3) de docs/architecture/primitive-catalog.md: se borra lo marcado 'muere' y los comandos y rutas viejos, y cada consumidor del workspace (deskops, specIR, graph_ui, marcado) recibe por su inbox el reemplazo de lo que usa.

## Scope

_State what is in scope and what is out of scope._

src/sldb (CLI vieja, sldb serve viejo, alias), notas a los inbox de los consumidores.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q

## Done When

_Name the observable condition that makes the task complete._

Ninguna entrada marcada 'muere' en contracts/primitive_catalog.json sigue existiendo y la suite completa de sldb pasa
