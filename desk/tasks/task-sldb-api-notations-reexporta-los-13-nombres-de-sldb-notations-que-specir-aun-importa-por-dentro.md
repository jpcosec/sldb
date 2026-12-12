---
sldb:
  by: agent
  at: '2026-12-12T11:35:08Z'
  authority: generated
  via: create_document
id: task-sldb-api-notations-reexporta-los-13-nombres-de-sldb-notations-que-specir-aun-importa-por-dentro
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

# sldb.api.notations reexporta los 13 nombres de sldb.notations que specIR aún importa por dentro

## Rationale

_Explain why this task exists or the business driver behind it._

Después de 338d2f593 specIR todavía toma de sldb.notations SHAPES, NotationSpec, PaletteSpec, load_notation, notation_palette, check_palette, contrast, resolve_color y cinco errores (nota 20261212-083440-suggestion-sldb-api-notations-13-nombres-que-specir-todav-a-toma-de-sldb-notations).

## Goal

_Describe the concrete result this task must produce._

Todo lo que specIR importa hoy de sldb.notations se importa desde sldb.api.notations.

## Scope

_State what is in scope and what is out of scope._

Entra: la reexportación, la taxonomía si corresponde y el test de exportaciones. No entra: mover las notaciones builtin a specIR.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/api/notations/__init__.py

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/notations/test_notation_models_and_builtins.py tests/test_command_taxonomy.py

## Done When

_Name the observable condition that makes the task complete._

El test de exportaciones de sldb.api.notations importa los 13 nombres de la nota y falla sin el cambio.
