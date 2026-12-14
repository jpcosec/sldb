---
sldb:
  by: agent
  at: '2026-12-14T20:44:32Z'
  authority: generated
  via: create_document
id: task-models-validate-resuelve-anotaciones-diferidas-de-modelos-con-submodelos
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

# models validate resuelve anotaciones diferidas de modelos con submodelos

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Nota desk/inbox/20261211-154816 (antonia-lab): sldb models validate falla con 'X is not fully defined' en modelos con from __future__ import annotations y submodelos anidados, mientras stores check sí los valida. Debe hacer model_rebuild con el namespace del módulo.

## Scope

_State what is in scope and what is out of scope._

src/sldb (models validate), test con un modelo sintético con anotaciones diferidas y un submodelo.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/models

## Done When

_Name the observable condition that makes the task complete._

models validate acepta el modelo sintético que hoy rechaza
