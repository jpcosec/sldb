---
sldb:
  by: agent
  at: '2026-12-12T02:27:10Z'
  authority: generated
  via: create_document
id: task-las-reglas-on-check-pueden-tomar-una-arista-autorada-relationdoc-como-sujeto-y-leer-sus-attributes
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

# Las reglas on_check pueden tomar una arista autorada (RelationDoc) como sujeto y leer sus attributes

## Rationale

_Explain why this task exists or the business driver behind it._

Se separó de la tarea de los facts de import con línea: el pedido de specIR (nota 20261125-213716) incluía que una regla on_check lea los atributos de una arista. Es un cambio del motor de reglas (la vista del índice, rule_graph, dirty_set y los predicados) y toca la velocidad de todo lo que evalúa reglas, como el board.

## Goal

_Describe the concrete result this task must produce._

Una regla on_check con sujeto model <= RelationDoc evalúa cada arista autorada, lee sus attributes y nombra el sitio, sin cambiar el dominio ordinario de las demás reglas.

## Scope

_State what is in scope and what is out of scope._

Entra: el elemento por arista en la vista del índice, su sello en la caché on_check y los predicados que lo leen. No entra: cambiar la forma de los facts de código.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/store/graph/backend/index_view.py, src/sldb/api/rules/rule_graph.py, src/sldb/api/rules/dirty_set.py

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/api/test_rules_evaluation.py

## Done When

_Name the observable condition that makes the task complete._

Un test con una regla on_check sobre RelationDoc lee un atributo de la arista y falla sin el cambio; deskops view board sobre el desk de deskops tarda lo mismo que antes, medido.
