---
sldb:
  by: agent
  at: '2026-12-17T21:58:06Z'
  authority: generated
  via: create_document
id: task-borrar-un-documento-lleva-razon-y-revisa-sus-referencias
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

# Borrar un documento lleva razón y revisa sus referencias

## Rationale

_Explain why this task exists or the business driver behind it._

Pedido de deskops (inbox 20261216-222243), triado en task-triar-las-seis-capacidades.

## Goal

_Describe the concrete result this task must produce._

delete_document recibe una razón, se niega si el documento tiene referencias (salvo que se pida quitarlas o reescribirlas con rewrite_references) y la razón queda en el evento sldb.document.deleted

## Scope

_State what is in scope and what is out of scope._

delete_document, su CLI y events. Reemplaza desk/retirements.jsonl de deskops

## Implementation Path

_Outline the expected implementation route or affected surface._

components/sldb/stores/documents/delete_document.py, components/sldb/stores/events*.py

## Validation

_List the checks required before this task can close._

- python -m pytest -q test/components/sldb/stores/documents

## Done When

_Name the observable condition that makes the task complete._

Borrar un documento referenciado falla sin cambiar nada; con la razón y sin referencias se borra y events devuelve sldb.document.deleted con la razón
