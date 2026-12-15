---
sldb:
  by: agent
  at: '2026-12-15T18:15:42Z'
  authority: generated
  via: create_document
id: task-apply-includes-registra-los-documentos-de-una-declaracion-en-un-lote-una-pasada-de-reglas-on-write-y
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

# apply_includes registra los documentos de una declaración en un lote: una pasada de reglas on-write y una reconstrucción de aristas al final

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Pedido de deskops, medido con cProfile (2026-12-15): apply_includes llama track_document_file de a un documento; cada uno corre las reglas on-write y reconstruye el índice de aristas, así que el costo crece al cuadrado. 16 deskops init se llevan 120 s de 128: 768 track_document_file (75 s), 1142 _rebuild_derived (45 s), 716 rule_graph (26 s), 1850 rebuild_edges_indexes. Camino: sldb.stores.apply_declaration.apply_includes -> track_document_file. Hacer: que apply_includes (y install_package, si pasa por lo mismo) registre todos los documentos en un lote, con una sola pasada de reglas on-write sobre el lote y una sola reconstrucción de aristas al final; reusar apply_batch o transaction si ya sirven. El resultado en el store debe ser el mismo que hoy (mismos documentos, aristas y alertas).

## Scope

_State what is in scope and what is out of scope._

apply_declaration, track_document_file y el camino de reconstrucción derivada en store, tests con corpus sintético.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q test/components/sldb/stores test/components/sldb/store

## Done When

_Name the observable condition that makes the task complete._

Registrar N documentos por apply_includes reconstruye las aristas una vez (test que cuenta las llamadas); el store resultante es igual al de registrar de a uno (test); el tiempo con N y 4N crece lineal, no al cuadrado (test)
