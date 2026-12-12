---
sldb:
  by: agent
  at: '2026-12-12T10:14:23Z'
  authority: generated
  via: create_document
id: task-sldb-api-expone-store-exists-path-si-una-ruta-es-un-store-sin-exigir-el-indice-construido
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

# sldb.api expone store_exists(path): si una ruta es un store, sin exigir el índice construido

## Rationale

_Explain why this task exists or the business driver behind it._

graph_ui necesita saber si una ruta es un store recién clonado (con store.yaml y sin índice derivado) y hoy lo resuelve mirando el nombre del archivo (graph_ui bed1d4a); sldb.api solo expone store_is_prepared, que exige el índice (nota 20261212-071310-suggestion-sldb-api-operaci-n-p-blica-para-saber-si-una-ruta-es-un-store-sin-exigir-el-ndice).

## Goal

_Describe the concrete result this task must produce._

sldb.api.store_exists(path) responde si la ruta es un store declarado, sin construir ni exigir el índice, usando sldb.store.layout.store_exists.

## Scope

_State what is in scope and what is out of scope._

Entra: la exportación pública, su documentación en la taxonomía de la API y un test. No entra: cambiar store_is_prepared.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/api/__init__.py, docs/architecture/command-taxonomy.md

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/test_command_taxonomy.py tests/api/test_api_stores.py

## Done When

_Name the observable condition that makes the task complete._

Un test ve store_exists verdadero en un store recién declarado sin índice y falso en una carpeta cualquiera; test_api_matches_the_document pasa.
