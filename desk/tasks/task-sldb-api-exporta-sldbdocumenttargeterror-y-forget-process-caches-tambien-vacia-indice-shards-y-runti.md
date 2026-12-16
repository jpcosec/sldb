---
sldb:
  by: agent
  at: '2026-12-16T00:58:56Z'
  authority: generated
  via: create_document
id: task-sldb-api-exporta-sldbdocumenttargeterror-y-forget-process-caches-tambien-vacia-indice-shards-y-runti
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

# sldb.api exporta SLDBDocumentTargetError y forget_process_caches también vacía índice, shards y runtime tras una escritura externa

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

Pedido de minegocio (nota 20261215-214846): hoy importa de internos `SLDBDocumentTargetError` (`sldb.core.exceptions`) y, tras escribir fuera de la API, invalida a mano `documents_hash.new_operation`, `store.io.invalidate_index_cache`, `store.io.shards.invalidate_shard_cache` y `store.runtime_cache.invalidate_runtime_cache`. Resultado: `SLDBDocumentTargetError` sale de la raíz de `sldb.api`, y `sldb.api.forget_process_caches(store)` deja al proceso como si nunca hubiera leído ese store (incluye esas cuatro invalidaciones); su docstring dice que es lo que se llama tras escribir fuera de la API. `SLDBError` ya está en la raíz.



## Scope

Dentro: los dos cambios, el contrato de la API, la taxonomía y un test que escribe un shard por fuera, llama `forget_process_caches(store)` y lee el valor nuevo sin reabrir nada a mano. Fuera: tocar minegocio (se le avisa por nota).



## Implementation Path

Registrar esas invalidaciones en `components/sldb/ports/process_caches.py` (con `register_process_cache` o un `forget_store`) desde donde viven, sin que `ports` importe capas de arriba. Exportar la excepción en `components/sldb/api/__init__.py` y agregarla a `test/components/sldb/api/test_api_surface_contract.py`.



## Validation

_List the checks required before this task can close._

- el test de escritura externa pasa; pasan API, taxonomía, código limpio, capas y ejes

## Done When

_Name the observable condition that makes the task complete._

minegocio puede dejar de importar internos de sldb para esto.
