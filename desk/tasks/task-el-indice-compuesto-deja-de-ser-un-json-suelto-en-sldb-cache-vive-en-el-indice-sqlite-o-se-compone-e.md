---
sldb:
  by: agent
  at: '2026-12-15T17:25:21Z'
  authority: generated
  via: create_document
id: task-el-indice-compuesto-deja-de-ser-un-json-suelto-en-sldb-cache-vive-en-el-indice-sqlite-o-se-compone-e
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

# El índice compuesto deja de ser un JSON suelto en .sldb_cache: vive en el índice SQLite o se compone en memoria

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

JP decidió que los derivados no se escriban sueltos en disco y vivan en el SQL de sldb. Lo que queda en .sldb_cache es de sldb: composed/*.json (el índice compuesto; en el desk de deskops 110-123 MB y unas 5 veces eso en memoria al leerlo), documents_dirty.json y locks/. Medir primero qué cuesta componer en memoria contra leer el JSON, con un corpus sintético grande; elegir entre guardar el compuesto en tablas del índice SQLite (consultable por documento, sin cargarlo entero) o componerlo al vuelo; mover documents_dirty al índice; dejar locks donde corresponda a un lock de archivo y decir por qué. Anotar la medición y la decisión en docs/architecture.

## Scope

_State what is in scope and what is out of scope._

El índice compuesto (composed_disk y quien lo lee), documents_dirty, el índice SQLite, docs/architecture, tests con corpus sintético.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q -n 3 test

## Done When

_Name the observable condition that makes the task complete._

No se escribe composed/*.json ni documents_dirty.json; la lectura del compuesto no carga todo en memoria (test con N y 4N); la suite entera da los mismos fallos
