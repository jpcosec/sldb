---
sldb:
  by: agent
  at: '2026-12-18T02:38:14Z'
  authority: generated
  via: create_document
id: task-ad10-la-direccion-canonica-de-un-documento-vale-donde-vale-su-export-id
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

# AD10 la dirección canónica de un documento vale donde vale su export id

## Rationale

_Explain why this task exists or the business driver behind it._

specIR (nota 20261217-232104) ya lee la forma canónica pero no puede escribirla: DocRef, los campos de referencia declarados y la búsqueda de vistas y specs solo aceptan Modelo:nombre.

## Goal

_Describe the concrete result this task must produce._

[store:]st/Modelo/nombre vale en DocRef, en los campos de referencia declarados y en resolve_view/projection_view/notation_context igual que Modelo:nombre.

## Scope

_State what is in scope and what is out of scope._

sldb components: doc_ref, declared_references, views/notations. Sin migrar datos.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- PYTHONPATH=components:bases python -m pytest -q test/components/sldb/store/test_canonical_doc_refs.py

## Done When

_Name the observable condition that makes the task complete._

Un spec con refs st/TaskDoc/x valida y su arista resuelve; resolve_view y la vista por ViewDoc aceptan st/SpecDoc/x y st/ViewDoc/x; specIR avisado.
