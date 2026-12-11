---
sldb:
  by: agent
  at: '2026-12-11T23:03:31Z'
  authority: generated
  via: create_document
id: task-los-nodos-de-componentes-aceptan-un-campo-propio-partition-o-x-que-layout-by-puede-leer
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

# Los nodos de componentes aceptan un campo propio (partition o x-…) que layout.by puede leer

## Rationale

_Explain why this task exists or the business driver behind it._

El NodeModel de componentes es extra=forbid y solo acepta label, kind, contains, atoms, refs y href (src/sldb/models/notation/diagram_specs/component/node_model.py:11), así que un layout partition-lanes no tiene campo por el que partir y hubo que convertir las specs a activity.

## Goal

_Describe the concrete result this task must produce._

Un nodo de componentes puede declarar partition (o campos x-… como StepModel) y ese dato llega al SpecNodeDoc para que layout.by lo lea.

## Scope

_State what is in scope and what is out of scope._

Entra: NodeModel, la sincronización a SpecNodeDoc y la lectura en la vista resuelta. No entra: partir por la caja contenedora en graph_ui (nota hermana a graph_ui).

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/models/notation/diagram_specs/component/node_model.py, src/sldb/api/notations/spec_sync_docs.py, src/sldb/models/notation/spec_doc.py

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/notations/test_component_spec_graph.py tests/notations/test_layout_partition_lanes.py

## Done When

_Name the observable condition that makes the task complete._

Una spec de componentes con partition en los nodos se sincroniza sin error y la vista resuelta expone ese campo por nodo.
