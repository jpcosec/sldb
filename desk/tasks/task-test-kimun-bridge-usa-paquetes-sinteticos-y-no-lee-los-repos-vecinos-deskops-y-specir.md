---
sldb:
  by: agent
  at: '2026-12-14T07:46:27Z'
  authority: generated
  via: create_document
id: task-test-kimun-bridge-usa-paquetes-sinteticos-y-no-lee-los-repos-vecinos-deskops-y-specir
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

# test_kimun_bridge usa paquetes sintéticos y no lee los repos vecinos deskops y specir

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

tests/store/test_kimun_bridge.py::test_sldb_builtin_models_package_and_workspace_bridge pasa en cualquier checkout o worktree: arma en tmp_path paquetes kimun sintéticos con la forma de los de deskops y specir en vez de leer ../deskops y ../specir, que no existen junto a un worktree

## Scope

_State what is in scope and what is out of scope._

Solo ese test y, si hace falta, un helper de fixtures en tests/; el código de sldb no cambia. Ni el test ni el código nombran a deskops ni specir: los ids sintéticos son de un consumidor inventado.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/store/test_kimun_bridge.py

## Done When

_Name the observable condition that makes the task complete._

El test pasa desde un worktree en /dev/shm sin repos vecinos y desde el checkout normal
