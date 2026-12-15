---
sldb:
  by: agent
  at: '2026-12-15T01:53:37Z'
  authority: generated
  via: create_document
id: task-abrir-un-store-deja-tres-descriptores-tomados-para-siempre-la-cache-de-conexiones-sqlite-no-se-liber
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

# Abrir un store deja tres descriptores tomados para siempre: la caché de conexiones SQLite no se libera

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Medido en sldb main: cada store abierto con sldb.api (init_store + read_store) deja 3 descriptores abiertos (index.sqlite, -wal, -shm) que nunca se cierran; 30 stores = 90 fds. Con ulimit 1024, un proceso que abre unos 330 stores falla con 'Too many open files' / 'unable to open database file': pasa en la suite (187 errores al correr tests/notations, serve, store, models y api juntos con -n 4) y pasaría en un servidor de larga vida (sldb serve, sldb mcp). Encontrar dónde se cachean las conexiones por store y acotarlo (cerrar al terminar la operación, o caché LRU con tope que cierra al desalojar), sin perder el beneficio de reusar la conexión dentro de una operación.

## Scope

_State what is in scope and what is out of scope._

src/sldb (caché de conexiones del índice), test que abre N stores y mide /proc/self/fd.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q -n 4 tests/notations tests/test_serve.py tests/serve tests/store tests/models tests/api

## Done When

_Name the observable condition that makes the task complete._

Abrir y leer 300 stores en un proceso deja el número de fds acotado (no crece con N); el conjunto completo de tests con -n 4 ya no da Too many open files
