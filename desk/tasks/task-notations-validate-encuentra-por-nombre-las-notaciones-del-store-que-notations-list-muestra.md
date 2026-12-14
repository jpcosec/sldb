---
sldb:
  by: agent
  at: '2026-12-14T21:16:50Z'
  authority: generated
  via: create_document
id: task-notations-validate-encuentra-por-nombre-las-notaciones-del-store-que-notations-list-muestra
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

# notations validate encuentra por nombre las notaciones del store que notations list muestra

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Nota desk/inbox/20261214-180947-suggestion-notations-validate-no-encuentra-notaciones-del-store-y-las-aristas-de-una-vista-de-proyecci-n-no-reciben-estilo-del-link.md (antonia-lab): sldb notations validate <nombre> responde unknown notation para notaciones del store (component, anillos) que notations list sí lista.

## Scope

_State what is in scope and what is out of scope._

src/sldb/cli/commands/notations_validate*.py; test con una notación sintética sembrada en el store.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/notations

## Done When

_Name the observable condition that makes the task complete._

notations validate <nombre> de una NotationDoc del store la valida
