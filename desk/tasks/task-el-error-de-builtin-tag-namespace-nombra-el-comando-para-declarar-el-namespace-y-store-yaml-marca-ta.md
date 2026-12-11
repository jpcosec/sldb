---
sldb:
  by: agent
  at: '2026-12-11T23:03:30Z'
  authority: generated
  via: create_document
id: task-el-error-de-builtin-tag-namespace-nombra-el-comando-para-declarar-el-namespace-y-store-yaml-marca-ta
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

# El error de builtin:tag_namespace nombra el comando para declarar el namespace y store.yaml marca tag_namespaces como derivado

## Rationale

_Explain why this task exists or the business driver behind it._

Ante SLDBRuleViolationError rules/builtin:tag_namespace el mensaje lista los namespaces declarados pero no dice cómo declarar uno (src/sldb/api/rules/builtin_tag_rules.py:54), y tag_namespaces en .sldb/store.yaml se editó a mano y desk update lo borró al regenerar.

## Goal

_Describe the concrete result this task must produce._

El mensaje de la regla sugiere `deskops atoms add-namespace <ns>` y store.yaml declara tag_namespaces como derivado de desk/atoms/tag-namespaces.yaml.

## Scope

_State what is in scope and what is out of scope._

Entra: el texto/datos del finding en builtin_tag_rules y la marca de derivado en store.yaml. No entra: declarar namespaces nuevos ni cambiar la regla.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/api/rules/builtin_tag_rules.py, src/sldb/store/layout.py

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/store/test_semantic_dag_walk.py

## Done When

_Name the observable condition that makes the task complete._

Un test de la regla muestra el comando sugerido en el mensaje, y regenerar el store no pierde un namespace declarado a mano.
