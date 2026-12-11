---
sldb:
  by: agent
  at: '2026-12-11T23:03:26Z'
  authority: generated
  via: create_document
id: task-sldb-notations-validate-rechaza-un-yaml-con-una-clave-duplicada-en-vez-de-quedarse-con-la-ultima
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

# sldb notations validate rechaza un YAML con una clave duplicada en vez de quedarse con la última

## Rationale

_Explain why this task exists or the business driver behind it._

Un spec de MEPU traía `data:` dos veces y validate lo aceptó en silencio: el loader se quedó con la última y la primera se perdió. Ya existe UniqueKeyLoader (src/sldb/selfdoc/unique_yaml.py:8) pero los loaders de notations usan yaml.safe_load (src/sldb/notations/notation_files.py:35, src/sldb/models/notation/diagram_specs/loader/read_raw.py:16).

## Goal

_Describe the concrete result this task must produce._

notations validate (y la carga de specs y paletas) falla ante una clave duplicada en cualquier mapa del YAML, con la clave nombrada en el error.

## Scope

_State what is in scope and what is out of scope._

Entra: usar UniqueKeyLoader en notation_files, palette_files y read_raw, o un loader único compartido. No entra: claves duplicadas en store.yaml ni en otros loaders fuera de notations.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/selfdoc/unique_yaml.py, src/sldb/notations/notation_files.py, src/sldb/notations/palette_files.py, src/sldb/models/notation/diagram_specs/loader/read_raw.py

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/notations/test_notations_validate_cli.py

## Done When

_Name the observable condition that makes the task complete._

Un spec con `data:` repetida hace fallar validate con un error que nombra la clave duplicada, y los tests de notations.validate existentes siguen verdes.
