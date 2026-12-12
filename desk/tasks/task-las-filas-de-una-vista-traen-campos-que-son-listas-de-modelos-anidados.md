---
sldb:
  by: agent
  at: '2026-12-12T19:35:19Z'
  authority: generated
  via: create_document
id: task-las-filas-de-una-vista-traen-campos-que-son-listas-de-modelos-anidados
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

# Las filas de una vista traen campos que son listas de modelos anidados

## Rationale

_Explain why this task exists or the business driver behind it._

Para mostrar las fases del DAG en el board, deskops tuvo que leer el BoardDoc aparte (deskops 7517bf4e2, _board_phases en cli/commands/view.py) porque la proyección del índice que sldb arma para una fila de vista solo lleva escalares y listas de escalares; phases es una lista de modelos (Phase).

## Goal

_Describe the concrete result this task must produce._

Una ViewDoc puede pedir un campo que es lista de modelos anidados y la fila lo trae serializado, de modo que un consumidor no lee el documento aparte.

## Scope

_State what is in scope and what is out of scope._

Entra: la proyección de filas de vista con campos de modelos anidados (declarados en la vista), test sintético. No entra: cambiar deskops (se adapta después).

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/api/views

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/api/test_views.py

## Done When

_Name the observable condition that makes the task complete._

Test: un modelo con un campo lista de submodelos y una vista que lo pide; la fila trae la lista con sus campos. Falla sin el cambio.
