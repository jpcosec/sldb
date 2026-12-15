---
sldb:
  by: agent
  at: '2026-12-15T20:58:54Z'
  authority: generated
  via: create_document
id: task-las-filas-de-documento-cacheadas-pasan-al-indice-sqlite-y-stores-build-borra-el-documents-dirty-json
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

# Las filas de documento cacheadas pasan al índice SQLite y stores build borra el documents_dirty.json viejo

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Pedido de deskops (2026-12-15), tras b1ed86de0: .sldb_cache todavía tiene document_rows/<hash>.json (en un desk nuevo tras init, graph build y view board) y, en desks viejos, documents_dirty.json de antes del cambio, que stores build no limpia. JP decidió que los derivados vivan en el SQL de sldb y no sueltos en disco. Hacer: las filas de documento cacheadas viven en el índice SQLite o se recomponen en memoria (medir cuál, como se hizo con el compuesto), sin que leer escriba el índice; drop_disk_caches/stores build borra documents_dirty.json y document_rows/ legados. Tras un build, .sldb_cache queda solo con locks/.

## Scope

_State what is in scope and what is out of scope._

store (caché de filas de documento, disk_caches), build_store, tests con corpus sintético; los tests de no-escritura de MCP siguen pasando.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q test/components/sldb/store test/components/sldb/views test/bases/sldb/mcp

## Done When

_Name the observable condition that makes the task complete._

Test: tras init+build+run_view en un store sintético, .sldb_cache contiene solo locks/; un documents_dirty.json legado desaparece con stores build; test/bases/sldb/mcp pasa
