---
sldb:
  by: agent
  at: '2026-12-26T04:32:57Z'
  authority: generated
  via: create_document
id: task-el-compilador-a-kimun-declara-datatype-las-relaciones-de-campos-literales
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on: []
pills: []
files:
- components/sldb/models/kimun_relations.py
- test/components/sldb/store/test_kimun_bridge.py
- kimun/packages/sldb/models/src/sldb/models.clj
- kimun/packages/sldb/models/pkg.edn
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# El compilador a kimun declara datatype las relaciones de campos literales

## Rationale

_Explain why this task exists or the business driver behind it._

Las relaciones de campos literales salian como :property y kimun no podia validar su objeto

## Goal

_Describe the concrete result this task must produce._

collect_relations emite :datatype cuando la NodeShape del campo lleva sh/datatype, :object para referencias y :property en lo demas o cuando los modelos no coinciden

## Scope

_State what is in scope and what is out of scope._

components/sldb/models/kimun_relations.py, su test y el paquete sldb regenerado

## Implementation Path

_Outline the expected implementation route or affected surface._

Derivar el tipo de _target_clause; fundir tipos distintos en :property

## Validation

_List the checks required before this task can close._

- pytest test/components/sldb/store/test_kimun_bridge.py

## Done When

_Name the observable condition that makes the task complete._

El test de tipos pasa y el paquete sldb regenerado solo cambia tipos de relacion
