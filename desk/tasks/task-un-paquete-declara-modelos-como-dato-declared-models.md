---
sldb:
  by: agent
  at: '2026-12-18T02:51:17Z'
  authority: generated
  via: create_document
id: task-un-paquete-declara-modelos-como-dato-declared-models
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

# Un paquete declara modelos como dato (declared_models)

## Rationale

_Explain why this task exists or the business driver behind it._

deskops (nota 20261217-231704, tarea C4b) quiere que sus tipos de tarea sean modelos declarados que heredan de TaskDoc, sin Python.

## Goal

_Describe the concrete result this task must produce._

PackageDeclaration.declared_models acepta ModelDeclaration con base; install_package los genera y registra.

## Scope

_State what is in scope and what is out of scope._

sldb stores/packages y model_create; docs/architecture/packages.md.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- PYTHONPATH=components:bases python -m pytest -q test/components/sldb/stores/test_install_declared_models.py

## Done When

_Name the observable condition that makes the task complete._

Una instalación con un modelo declarado que extiende un modelo del paquete lo registra y siembra sus documentos; reinstalar no cambia nada; deskops avisado.
