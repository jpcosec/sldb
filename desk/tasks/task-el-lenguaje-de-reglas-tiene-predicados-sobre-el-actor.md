---
sldb:
  by: agent
  at: '2026-12-17T21:58:00Z'
  authority: generated
  via: create_document
id: task-el-lenguaje-de-reglas-tiene-predicados-sobre-el-actor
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

# El lenguaje de reglas tiene predicados sobre el actor

## Rationale

_Explain why this task exists or the business driver behind it._

Pedido de deskops (inbox 20261216-222243), triado en task-triar-las-seis-capacidades.

## Goal

_Describe the concrete result this task must produce._

Una regla dice 'solo el dueño acepta' o 'el tester no es el ejecutor' con el actor de la escritura (sldb.by) o el de take_transition

## Scope

_State what is in scope and what is out of scope._

rules-language.md y su evaluador; el actor ya llega en la procedencia y en take_transition

## Implementation Path

_Outline the expected implementation route or affected surface._

components/sldb/store/graph/language, docs/architecture/rules-language.md

## Validation

_List the checks required before this task can close._

- python -m pytest -q test/components/sldb/store

## Done When

_Name the observable condition that makes the task complete._

Una RuleDoc on_write con predicado de actor rechaza la escritura de otro actor y acepta la del dueño, por la API y por la CLI
