---
sldb:
  by: agent
  at: '2026-12-17T21:59:13Z'
  authority: generated
  via: create_document
id: task-viewdoc-transitions-gates-une-holding-blocked-y-waiting-en-una-lista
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

# ViewDoc: transitions.gates une holding, blocked y waiting en una lista

## Rationale

_Explain why this task exists or the business driver behind it._

Decisión de task-tres-expresiones-que-faltan-en-viewdoc (pedido de deskops, R6): lo nuevo son claves de sección del ViewDoc, sin Python del consumidor.

## Goal

_Describe the concrete result this task must produce._

transitions acepta gates: <clave>. La fila recibe esa lista, una entrada por relación en el orden de transitions.relation, tomando la arista de holding, si no de blocked, si no de waiting; cada entrada {relation_type, target (tras el último ':'), condition, holds (vino de holding), summary (findings[0].what antes de ' | '), findings}; más <clave>_holding y <clave>_total. Una relación que no sale del nodo actual no aparece. Sin from_field: lista vacía y contadores en 0

## Scope

_State what is in scope and what is out of scope._

view_transitions.py (merge_gates en los dos retornos de row_transitions) y normalize_transitions en view_section_parts.py (gates es un identificador). Ejemplo: en ritual-execution, hands_to_testing holding, hands_to_closeout blocked con 'falta recibo', completes waiting -> gates de 3, gates_holding 1, gates_total 3

## Implementation Path

_Outline the expected implementation route or affected surface._

components/sldb/views/view_transitions.py, components/sldb/models/notation/view_section_parts.py, docs/architecture/views.md

## Validation

_List the checks required before this task can close._

- python -m pytest -q test/components/sldb/views

## Done When

_Name the observable condition that makes the task complete._

Un test con una arista en holding, una en blocked y una en waiting da gates en el orden declarado, gates_holding 1 y gates_total 3
