---
sldb:
  by: agent
  at: '2026-12-14T19:22:24Z'
  authority: generated
  via: create_document
id: task-sldb-sirve-las-24-primitivas-del-catalogo-por-fastmcp-con-code-mode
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

# sldb sirve las 24 primitivas del catálogo por fastmcp con code mode

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Paso 9 (1/3) de docs/architecture/primitive-catalog.md, decidido 2026-12-14: un servidor fastmcp que expone exactamente las 24 primitivas de contracts/primitive_catalog.json con el sobre común de §1 y code mode encendido, sobre sldb.api; las recetas no son herramientas.

## Scope

_State what is in scope and what is out of scope._

src/sldb (servidor nuevo junto a sldb mcp, sin borrar nada todavía), test contra un store sintético.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/mcp

## Done When

_Name the observable condition that makes the task complete._

Un test lista las herramientas del servidor y son las 24 del catálogo; una receta de §7 corre en code mode contra un store sintético
