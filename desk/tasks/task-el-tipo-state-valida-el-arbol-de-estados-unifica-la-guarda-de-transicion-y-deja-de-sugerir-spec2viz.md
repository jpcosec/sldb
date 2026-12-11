---
sldb:
  by: agent
  at: '2026-12-11T23:03:37Z'
  authority: generated
  via: create_document
id: task-el-tipo-state-valida-el-arbol-de-estados-unifica-la-guarda-de-transicion-y-deja-de-sugerir-spec2viz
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

# El tipo state valida el árbol de estados, unifica la guarda de transición y deja de sugerir spec2viz

## Rationale

_Explain why this task exists or the business driver behind it._

validate_state solo comprueba que initial y los extremos de cada transición existan (src/sldb/models/notation/diagram_specs/validator/validate_state.py:8): no valida el árbol de contains, ni una sola inicial por región, ni que el estado final sea alcanzable. Al sincronizar, la guarda state va a attributes.guard y en sequence a condition. Y el error de esquema todavía sugiere «spec2viz diagram schema» (src/sldb/models/notation/diagram_specs/loader/schema_error.py:20).

## Goal

_Describe the concrete result this task must produce._

El validador de state rechaza contains mal formado, más de una inicial por región y un final inalcanzable; la guarda de transición queda en un solo campo en state y sequence; el mensaje de error dice «specir diagram schema».

## Scope

_State what is in scope and what is out of scope._

Entra: validate_state, la sincronización de la guarda en notations sync y el texto de schema_error. No entra: renderizar statecharts en graph_ui.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/models/notation/diagram_specs/validator/validate_state.py, src/sldb/models/notation/diagram_specs/loader/schema_error.py, src/sldb/api/notations/spec_sync_docs.py

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/notations/test_spec_validator.py tests/notations/test_notations_sync_spec_cli.py

## Done When

_Name the observable condition that makes the task complete._

Tests nuevos cubren los tres rechazos del validador, una transición state y una sequence dejan la guarda en el mismo campo, y grep ya no encuentra «spec2viz diagram schema» en src/sldb.
