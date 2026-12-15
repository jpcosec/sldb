---
sldb:
  by: agent
  at: '2026-12-15T02:35:36Z'
  authority: generated
  via: create_document
id: task-test-cli-full-use-no-depende-de-la-identidad-de-git-de-la-maquina-y-test-stores-init-alerts-vuelve-a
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
task_type: task.debug
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# test_cli_full_use no depende de la identidad de git de la máquina y test_stores_init_alerts vuelve a pasar

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

En sldb main, en una máquina sin user.name/user.email de git (robocop2), tests/cli/test_cli_full_use.py da ~23 errores: su fixture hace git commit -qm base y falla con exit 1. El test debe fijar su propia identidad (GIT_AUTHOR_NAME/EMAIL y GIT_COMMITTER_* en el entorno del subprocess, o git -c user.name=... ) y no depender de la configuración global. Aparte, tests/store/test_update_fault_tolerance.py::test_stores_init_alerts_when_another_branch_already_has_a_store falla también en main: encontrar su causa y arreglarla (código o prueba), sin skip.

## Scope

_State what is in scope and what is out of scope._

tests/cli/test_cli_full_use.py y sus helpers; tests/store/test_update_fault_tolerance.py y lo que su causa requiera.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- HOME=$(mktemp -d) python -m pytest -q tests/cli/test_cli_full_use.py tests/store/test_update_fault_tolerance.py

## Done When

_Name the observable condition that makes the task complete._

Con HOME apuntando a un directorio vacío (sin gitconfig), tests/cli/test_cli_full_use.py y tests/store/test_update_fault_tolerance.py pasan
