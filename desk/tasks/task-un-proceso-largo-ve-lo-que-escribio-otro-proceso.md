---
sldb:
  by: agent
  at: '2026-12-18T02:59:26Z'
  authority: generated
  via: create_document
id: task-un-proceso-largo-ve-lo-que-escribio-otro-proceso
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
closeout_evidence:
- tests
- commit
---

# Un proceso largo ve lo que escribió otro proceso

## Rationale

_Explain why this task exists or the business driver behind it._

specIR (alerta 20261217-234754): sldb.api en un proceso largo no ve un ViewDoc que el MCP escribió en otro proceso; la CLI sí lo ve.

## Goal

_Describe the concrete result this task must produce._

Una escritura de otro proceso invalida las cachés por operación en la siguiente llamada, sin una función pública de invalidación.

## Scope

_State what is in scope and what is out of scope._

sldb store: runtime_cache_signature, io/index_schema.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- PYTHONPATH=components:bases python -m pytest -q test/components/sldb/store/test_sees_other_process_writes.py

## Done When

_Name the observable condition that makes the task complete._

list_projection_views ve una vista guardada por otro proceso; las escrituras propias no cuentan como ajenas; specIR avisado.
