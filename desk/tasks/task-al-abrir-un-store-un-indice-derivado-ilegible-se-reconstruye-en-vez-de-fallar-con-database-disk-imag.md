---
sldb:
  by: agent
  at: '2026-12-14T21:53:12Z'
  authority: generated
  via: create_document
id: task-al-abrir-un-store-un-indice-derivado-ilegible-se-reconstruye-en-vez-de-fallar-con-database-disk-imag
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

# Al abrir un store, un índice derivado ilegible se reconstruye en vez de fallar con database disk image is malformed

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

antonia-lab vio tres veces 'database disk image is malformed' en .sldb/core/index.sqlite tras dos deskops review dispose seguidos (nota de deskops 20261212-154825). El índice es derivado y no se versiona: sldb (que es su dueño) debe detectar al abrirlo que está dañado (sqlite3.DatabaseError malformed / not a database, o PRAGMA quick_check), moverlo aparte y reconstruirlo desde store.yaml y el Markdown antes de la operación, sin que el consumidor reintente nada. Un intento de deskops de hacerlo en su CLI reintentando la orden entera se descartó: duplicaría mutaciones y usaba internos de sldb.

## Scope

_State what is in scope and what is out of scope._

src/sldb (apertura del store/índice), test con un índice corrompido a mano en un store sintético.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/store

## Done When

_Name the observable condition that makes the task complete._

Con un index.sqlite corrompido (bytes basura), una lectura y una escritura por sldb.api funcionan y dejan un índice sano; se avisa por stderr o finding que se reconstruyó
