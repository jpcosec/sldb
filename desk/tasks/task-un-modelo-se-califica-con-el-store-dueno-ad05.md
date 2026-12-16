---
sldb:
  by: agent
  at: '2026-12-16T18:26:06Z'
  authority: generated
  via: create_document
id: task-un-modelo-se-califica-con-el-store-dueno-ad05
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

# Un modelo se califica con el store dueno (AD05)

## Rationale

_Explain why this task exists or the business driver behind it._

En el indice compuesto, el modelo de un store vinculado entra sin calificar (st/TaskDoc): dos clases con el mismo nombre en stores distintos se mezclan en un nodo (D4, confirmado por JP).

## Goal

_Describe the concrete result this task must produce._

El nodo de un modelo nombra al store que lo define; un modelo heredado se ve con la direccion del store dueno.

## Scope

_State what is in scope and what is out of scope._

Ids de modelo y de campo de un store vinculado, el modelo heredado, model-federation-on-the-graph.md.

## Implementation Path

_Outline the expected implementation route or affected surface._

components/sldb/store/edge_index/, test/components/sldb/store/

## Validation

_List the checks required before this task can close._

- test/components/sldb/store/test_models_named_by_owner.py

## Done When

_Name the observable condition that makes the task complete._

En un store que enlaza a otro, la direccion del modelo heredado nombra al store dueno; dos stores con un modelo del mismo nombre dan dos nodos y ninguna mezcla de campos.
