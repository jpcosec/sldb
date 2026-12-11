---
sldb:
  by: agent
  at: '2026-12-11T23:03:27Z'
  authority: generated
  via: create_document
id: task-start-y-end-son-opcionales-en-las-specs-de-actividad-diagramas-que-son-un-lazo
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

# start y end son opcionales en las specs de actividad (diagramas que son un lazo)

## Rationale

_Explain why this task exists or the business driver behind it._

ActivityData exige start y end (src/sldb/models/notation/diagram_specs/activity/activity_data.py:13 y :17), así que un lazo obliga a inventar un primer y último paso y la vista dibuja un inicio/fin que no significan nada.

## Goal

_Describe the concrete result this task must produce._

Una spec de actividad sin start ni end valida; al sincronizar no se marca initial ni final, y el layout toma como raíces los pasos sin entradas.

## Scope

_State what is in scope and what is out of scope._

Entra: modelo ActivityData, su validador y la sincronización a SpecDoc en sldb. No entra: el layout de carriles de graph_ui, que ya toma raíces sin entradas (flowRanks).

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/models/notation/diagram_specs/activity/activity_data.py, src/sldb/models/notation/diagram_specs/validator/validate.py, src/sldb/api/notations/spec_sync_docs.py

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/notations/test_spec_validator.py tests/notations/test_notations_sync_spec_cli.py

## Done When

_Name the observable condition that makes the task complete._

Un spec de actividad sin start ni end se sincroniza sin initial/final marcados y un test nuevo cubre el caso del lazo.
