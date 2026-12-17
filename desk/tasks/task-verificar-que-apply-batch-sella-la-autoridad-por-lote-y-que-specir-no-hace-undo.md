---
sldb:
  by: agent
  at: '2026-12-17T18:29:28Z'
  authority: generated
  via: create_document
id: task-verificar-que-apply-batch-sella-la-autoridad-por-lote-y-que-specir-no-hace-undo
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on: []
pills: []
files: []
pointers:
- 'code:components/sldb/stores/documents/apply_batch.py::'
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# Verificar que apply_batch sella la autoridad por lote y que specIR no hace undo

## Rationale

_Explain why this task exists or the business driver behind it._

Notas de specIR (inbox 20261217-023502 y 030314): specIR escribe un lote atomico con autoridad theorem/generated segun la tabla IR05; undo es de sldb. Falta confirmar que sldb lo cumple.

## Goal

_Describe the concrete result this task must produce._

apply_batch sella la autoridad del lote segun IR05 y no hay undo fuera de sldb

## Scope

_State what is in scope and what is out of scope._

components/sldb/stores/documents/apply_batch.py

## Implementation Path

_Outline the expected implementation route or affected surface._

components/sldb/stores/documents/apply_batch.py

## Validation

_List the checks required before this task can close._

- python -m pytest -q test/components/sldb/stores/documents

## Done When

_Name the observable condition that makes the task complete._

Tests cubren lote observado+derivado (generated), solo derivado (theorem) y que el lote es atomico
