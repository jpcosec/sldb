---
sldb:
  by: agent
  at: '2026-12-12T11:15:13Z'
  authority: generated
  via: create_document
id: task-sldb-api-des-prepara-un-store-y-deja-stale-un-documento-y-una-lectura-no-hace-mkdir-del-directorio-d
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

# sldb.api des-prepara un store y deja stale un documento, y una lectura no hace mkdir del directorio del índice

## Rationale

_Explain why this task exists or the business driver behind it._

Las pruebas de graph_ui (ce26ece) resuelven por dentro de sldb.store.io tres cosas sin operación pública: dejar un store sin preparar (hoy borran core/index.sqlite a mano), dejar stale un documento borrando su shard de aristas (hoy delete_shard por ruta virtual), y Database.__init__ hace mkdir(parents=True, exist_ok=True) en cada conexión, lo que ensucia la auditoría de que un GET no escribe (nota 20261212-081438-suggestion-sldb-api-des-preparar-un-store-dejar-stale-un-documento-y-no-hacer-mkdir-en-cada-lectura).

## Goal

_Describe the concrete result this task must produce._

sldb.api ofrece una operación nombrada para des-preparar un store y otra para dejar stale un documento sin nodo, y abrir la base para leer no toca el disco si el directorio ya existe.

## Scope

_State what is in scope and what is out of scope._

Entra: las dos operaciones públicas, su documentación en la taxonomía y el arreglo de Database.__init__. No entra: cambiar cómo se prepara un store.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/api/stores, src/sldb/store/index_db

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/api/test_api_stores.py tests/test_command_taxonomy.py tests/store

## Done When

_Name the observable condition that makes the task complete._

Tests: después de des-preparar, store_is_prepared es falso y store_exists verdadero; un documento dejado stale aparece stale sin nodo; abrir la base para leer sobre un directorio existente no llama a mkdir. test_api_matches_the_document pasa.
