---
sldb:
  by: agent
  at: '2026-12-12T23:34:51Z'
  authority: generated
  via: create_document
id: task-una-operacion-publica-de-solo-lectura-reporta-stale-y-data-mutation-sin-refrescar-el-indice-y-da-las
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

# Una operación pública de solo lectura reporta stale y data_mutation sin refrescar el índice, y da las aristas entrantes de un documento stale

## Rationale

_Explain why this task exists or the business driver behind it._

Nota 20261212-203425-suggestion-api-p-blica-de-solo-lectura-para-stale-y-data-mutation-que-no-absorba-la-edici-n-y-dependientes-de-un-documento-stale de graph_ui (vista Changes, deb7588): la primera apertura del store dispara stale_refresh y reindexa una edición manual válida, así la data_mutation de check_store desaparece; graph_ui tiene que llamar check_store antes de abrir el store. Y el índice compuesto descarta como colgantes las aristas entrantes de un documento stale cuyo shard se borró, así que sus dependientes salen vacíos.

## Goal

_Describe the concrete result this task must produce._

En sldb.api, una operación de solo lectura que devuelve juntos los documentos stale y las data_mutation sin refrescar ni absorber nada (no dispara stale_refresh ni escribe), y las aristas entrantes de un documento aunque esté stale.

## Scope

_State what is in scope and what is out of scope._

Entra: la operación en la API, su fila en la taxonomía y tests sintéticos. No entra: graph_ui.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/api/stores/, src/sldb/api/edges/

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/store tests/api/test_api_stores.py tests/test_command_taxonomy.py

## Done When

_Name the observable condition that makes the task complete._

Test: tras editar a mano un documento de forma válida, la operación reporta su data_mutation; abrir después el store no cambia lo que la operación reportó antes, y la operación no modificó el índice (mismo hash). Test: un documento con su shard borrado (mark_document_stale) conserva sus aristas entrantes en la operación. Fallan sin el cambio.
