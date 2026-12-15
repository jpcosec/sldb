---
sldb:
  by: agent
  at: '2026-12-15T01:45:00Z'
  authority: generated
  via: create_document
id: task-sldb-api-distingue-store-no-encontrado-y-store-no-preparado-con-subclases-de-sldbstoreerror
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

# sldb.api distingue store no encontrado y store no preparado con subclases de SLDBStoreError

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Nota desk/inbox/20261214-224339-suggestion-sldb-api-distingue-store-no-encontrado-y-no-preparado-sin-comparar-el-texto-del-error.md (graph_ui): hoy read_store y compañía lanzan SLDBStoreError con el texto NOT_FOUND o NOT_PREPARED (src/sldb/api/stores/read_store.py) y graph_ui compara el mensaje en cinco lugares; 'store not found' le cae como 500. Agregar SLDBStoreNotFoundError y SLDBStoreNotPreparedError, subclases de SLDBStoreError (un except SLDBStoreError existente sigue funcionando), lanzarlas en cada sitio que hoy arma esos textos, y exportarlas en sldb.api con su fila en command-taxonomy.

## Scope

_State what is in scope and what is out of scope._

src/sldb/core/exceptions, src/sldb/api/stores, sldb.api.__all__, docs/architecture/command-taxonomy.md; test que distingue las dos por tipo.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/api tests/test_command_taxonomy.py

## Done When

_Name the observable condition that makes the task complete._

Un store inexistente lanza SLDBStoreNotFoundError y uno sin preparar SLDBStoreNotPreparedError, las dos atrapables como SLDBStoreError y exportadas en sldb.api
