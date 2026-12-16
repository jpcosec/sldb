---
sldb:
  by: agent
  at: '2026-12-16T17:46:44Z'
  authority: generated
  via: create_document
id: task-una-arista-puede-terminar-en-una-seccion-o-en-un-valor-ad06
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
from_drawer: desk/drawer/plans/direccion-unica-estructural-y-semantica/dag.yaml
---

# Una arista puede terminar en una seccion o en un valor (AD06)

## Rationale

_Explain why this task exists or the business driver behind it._

Un RelationDoc solo une documentos enteros; D5 (confirmado por JP) pide aristas hacia cualquier direccion estructural, y AD05 depende de esto.

## Goal

_Describe the concrete result this task must produce._

source_id y target_id de RelationDoc aceptan cualquier direccion estructural; la arista guarda el documento mas la ruta interna.

## Scope

_State what is in scope and what is out of scope._

RelationDoc, resolucion de aristas en edge_index, edges show y edges check, docs/architecture/edges.md.

## Implementation Path

_Outline the expected implementation route or affected surface._

components/sldb/store/edge_index/, components/sldb/models/, test/components/sldb/edges/

## Validation

_List the checks required before this task can close._

- test/components/sldb/edges/test_edges_to_any_address.py

## Done When

_Name the observable condition that makes the task complete._

Un RelationDoc entre un campo de un documento y un campo de otro se escribe, aparece en edges show con las dos rutas y se recorre; una ruta inexistente sale en edges check; las aristas de documento a documento no cambian.
