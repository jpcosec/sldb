---
sldb:
  by: agent
  at: '2026-12-13T19:31:33Z'
  authority: generated
  via: create_document
id: task-test-kimun-bridge-y-test-semantic-dag-walk-vuelven-a-pasar-en-main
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

# test_kimun_bridge y test_semantic_dag_walk vuelven a pasar en main

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Los dos tests que fallan en main pasan: test_kimun_bridge (el sha256 del lockfile esperado difiere del generado) y test_semantic_dag_walk (espera las facetas layer y type y recibe una lista vacía). Cada uno se arregla en el código si detecta un bug o se actualiza el valor esperado si el cambio fue legítimo, con la causa escrita en el commit.

## Scope

_State what is in scope and what is out of scope._

Entra: esos dos tests y lo mínimo de código que sus causas exijan en sldb. No entra: el repo kimun (congelado, solo lectura) ni otros tests.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/store/test_kimun_bridge.py tests/store/test_semantic_dag_walk.py
- python tools/check_axes.py

## Done When

_Name the observable condition that makes the task complete._

Los dos pasan; tools/check_axes.py y tools/check_layers.py siguen en PASS; los tests de tests/store no suman fallas respecto de main.
