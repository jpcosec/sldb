---
sldb:
  by: agent
  at: '2026-12-13T11:56:59Z'
  authority: generated
  via: create_document
id: task-una-lectura-de-sldb-no-reescribe-core-index-sqlite-cuando-solo-cambiaron-los-mtimes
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

# Una lectura de sldb no reescribe core/index.sqlite cuando solo cambiaron los mtimes

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Que leer (anchors check y cualquier lectura) no escriba en .sldb/ cuando el índice está stale solo por mtimes y los hashes de contenido coinciden: la lectura usa los hashes y no persiste mtimes, o persiste solo en .sldb_cache. Así 'leer no escribe en .sldb/' es verificable sin excluir archivos (nota desk/inbox/20261213-085629-suggestion-una-lectura-sldb-anchors-check-no-reescribe-core-index-sqlite-cuando-el-ndice-est-stale.md, de specIR).

## Scope

_State what is in scope and what is out of scope._

src/sldb/api/stores/index_refresh.py, stale_refresh.py y quien abre el store para leer; tests de lectura sin escritura

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- Test nuevo que clona un store sintético, corre anchors check y compara .sldb/ antes y después
- tests/api y tests/store sin fallas nuevas respecto de main
- Medir el tiempo de una lectura con el índice stale por mtimes, antes y después

## Done When

_Name the observable condition that makes the task complete._

En un checkout recién clonado (mtimes distintos, contenido igual), sldb anchors check y read_store dejan .sldb/ byte a byte igual, y un documento con contenido cambiado sigue detectándose como stale
