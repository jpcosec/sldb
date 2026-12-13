---
sldb:
  by: agent
  at: '2026-12-13T00:06:14Z'
  authority: generated
  via: create_document
id: task-store-changes-conserva-una-arista-entrante-cuyo-origen-es-un-subtipo-del-modelo-permitido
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

# store_changes conserva una arista entrante cuyo origen es un subtipo del modelo permitido

## Rationale

_Explain why this task exists or the business driver behind it._

Nota 20261212-210546-unclear-store-changes-no-devuelve-aristas-entrantes-cuyo-allowed-models-nombra-el-modelo-base-taskdoc-y-el-origen-es-un-subtipo-taskcodedoc de graph_ui: store_changes descarta una arista depends_on entrante desde un TaskCodeDoc porque el campo declara allowed_models=['TaskDoc'] y la comprobación compara el nombre exacto, sin reconocer el subtipo.

## Goal

_Describe the concrete result this task must produce._

Al reconstruir las aristas entrantes de un documento stale, allowed_models acepta subclases del modelo nombrado (como ya hace desk update con AtomAdrDoc/AtomDoc), con la función de sldb que ya resuelve subtipos.

## Scope

_State what is in scope and what is out of scope._

Entra: la comprobación de allowed_models en store_changes (y donde comparta el código), test sintético con un modelo base y un subtipo. No entra: graph_ui.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/api/stores/store_changes.py

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/api/test_store_changes.py

## Done When

_Name the observable condition that makes the task complete._

Test: un documento stale referido por un documento de un subtipo del modelo permitido conserva esa arista entrante en store_changes. Falla sin el cambio.
