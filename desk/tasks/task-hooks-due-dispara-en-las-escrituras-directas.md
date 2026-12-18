---
sldb:
  by: agent
  at: '2026-12-18T03:58:43Z'
  authority: generated
  via: create_document
id: task-hooks-due-dispara-en-las-escrituras-directas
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

# hooks_due dispara en las escrituras directas

## Rationale

_Explain why this task exists or the business driver behind it._

deskops (C7, deskops listen): docs create/update salían como sldb.document.write y hooks_due no disparaba.

## Goal

_Describe the concrete result this task must produce._

Las escrituras directas salen como create/update según el via de su sello.

## Scope

_State what is in scope and what is out of scope._

sldb stores/recent_writes.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- PYTHONPATH=components:bases python -m pytest -q test/components/sldb/stores/test_hooks_due.py

## Done When

_Name the observable condition that makes the task complete._

Un create_document y un save_document_payload disparan sus hooks; deskops avisado.
