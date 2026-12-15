---
sldb:
  by: agent
  at: '2026-12-15T15:48:15Z'
  authority: generated
  via: create_document
id: task-sldb-api-guarda-derivados-con-nombre-en-el-indice-sqlite-del-store-save-derived-y-load-derived-inval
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

# sldb.api guarda derivados con nombre en el índice SQLite del store: save_derived y load_derived, invalidados por index_generation

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Pedido de deskops (tarea B, 2026-12-15): deskops escribe tres derivados como archivos sueltos en .sldb_cache/ con la ruta a mano (snapshot de deskops graph build y dos JSON de self_reflection). JP decidió que los derivados no vivan sueltos en disco sino en el SQL de sldb. Hacer: sldb.api.save_derived(store, name, payload) y load_derived(store, name) -> payload | None, guardados en una tabla del índice SQLite del store, con la index_generation en que se escribieron; load_derived devuelve None si la generación cambió (el derivado quedó viejo). Payload JSON-serializable. Sin rutas de archivo en la API. Fila en command-taxonomy.md y test. Dato de contexto (no es parte de esta tarea): cargar el índice compuesto en JSON cuesta unos 5 GB de objetos por GB de archivo; si composed_disk pasa a SQLite, esta misma tabla sirve.

## Scope

_State what is in scope and what is out of scope._

El componente store (índice SQLite), la fachada sldb.api, command-taxonomy.md, tests.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q test/components/sldb/store test/components/sldb/api test/project/test_command_taxonomy.py

## Done When

_Name the observable condition that makes the task complete._

save_derived y load_derived se importan de sldb.api; un derivado guardado se lee igual; tras un cambio que mueve index_generation load_derived devuelve None; no se escribe ningún archivo fuera del índice
