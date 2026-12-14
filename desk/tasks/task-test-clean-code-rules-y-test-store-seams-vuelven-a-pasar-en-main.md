---
sldb:
  by: agent
  at: '2026-12-14T03:16:49Z'
  authority: generated
  via: create_document
id: task-test-clean-code-rules-y-test-store-seams-vuelven-a-pasar-en-main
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
task_type: task.refactor
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# test_clean_code_rules y test_store_seams vuelven a pasar en main

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Las reglas de código limpio de sldb (tests/test_clean_code_rules.py: largo de funciones y archivos, clases por archivo) y la de costuras (tests/test_store_seams.py) pasan en main: hoy fallan 114, que se acumularon con los cambios recientes.

## Scope

_State what is in scope and what is out of scope._

Entra: partir funciones y archivos que pasan los umbrales, y corregir los imports de sldb.core fuera de las costuras (edge_index/compose.py y los que salgan), sin cambiar comportamiento. No entra: subir los umbrales ni agregar excepciones, salvo una que ya exista en el mecanismo y se justifique en el commit.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/test_clean_code_rules.py tests/test_store_seams.py
- python -m pytest -q tests/api
- python tools/check_layers.py

## Done When

_Name the observable condition that makes the task complete._

pytest tests/test_clean_code_rules.py tests/test_store_seams.py en 0 fallas; tests/api sin fallas nuevas contra main; check_layers y check_axes en PASS.
