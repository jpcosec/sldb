---
sldb:
  by: agent
  at: '2026-12-14T19:22:51Z'
  authority: generated
  via: save_document_payload
id: task-la-cli-nueva-de-sldb-es-un-cliente-fino-del-servidor-de-primitivas
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on:
- task-sldb-sirve-las-24-primitivas-del-catalogo-por-fastmcp-con-code-mode
pills: []
files: []
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# La CLI nueva de sldb es un cliente fino del servidor de primitivas

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Paso 9 (2/3) de docs/architecture/primitive-catalog.md: la CLI para personas llama al servidor de primitivas (pocos nombres; setup, make, hooks y tools/ salen según §4) y no define operaciones propias.

## Scope

_State what is in scope and what is out of scope._

src/sldb/cli (CLI nueva en paralelo a la vieja), tests de aceptación de caja negra.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/cli

## Done When

_Name the observable condition that makes the task complete._

Cada comando de la CLI nueva se resuelve en una llamada a una primitiva o receta del catálogo, comprobado por un test contra contracts/primitive_catalog.json
