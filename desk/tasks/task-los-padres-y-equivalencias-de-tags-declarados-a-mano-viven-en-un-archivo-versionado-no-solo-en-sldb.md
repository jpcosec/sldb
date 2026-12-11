---
sldb:
  by: agent
  at: '2026-12-11T23:03:40Z'
  authority: generated
  via: create_document
id: task-los-padres-y-equivalencias-de-tags-declarados-a-mano-viven-en-un-archivo-versionado-no-solo-en-sldb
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
task_type: task.debug
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# Los padres y equivalencias de tags declarados a mano viven en un archivo versionado, no solo en .sldb_cache

## Rationale

_Explain why this task exists or the business driver behind it._

`sldb semantic parent add` y `equivalent add` escriben en .sldb_cache/semantic_dag.yaml (src/sldb/api/semantic/dag_writes.py, src/sldb/store/semantic_dag_sync.py; ruta en src/sldb/store/layout.py:49), y .sldb_cache no se versiona: borrar la caché puede perder declaraciones a mano. Falta verificarlo y, si se pierden, moverlas a un archivo versionado del store.

## Goal

_Describe the concrete result this task must produce._

Verificado si borrar .sldb_cache pierde padres/equivalencias declarados; si se pierden, esa declaración vive en un archivo versionado y la caché se reconstruye desde él.

## Scope

_State what is in scope and what is out of scope._

Entra: la verificación en el store de sldb y en los demás stores del workspace, y el cambio de lugar de escritura si hace falta. No entra: reindexar tags al cambiar __semantics__ (tarea hermana del drawer) ni cambiar ids.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/api/semantic/dag_writes.py, src/sldb/store/semantic_dag_sync.py, src/sldb/store/layout.py

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/store/test_semantic_dag_walk.py tests/store/test_semantic_rebuild.py

## Done When

_Name the observable condition that makes the task complete._

Un test declara un padre a mano, borra la caché, reconstruye y el padre sigue; o queda evidencia de que ya se reconstruía desde el store versionado.
