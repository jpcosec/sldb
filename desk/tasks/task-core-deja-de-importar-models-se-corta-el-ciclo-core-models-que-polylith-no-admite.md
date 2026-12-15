---
sldb:
  by: agent
  at: '2026-12-15T03:47:34Z'
  authority: generated
  via: create_document
id: task-core-deja-de-importar-models-se-corta-el-ciclo-core-models-que-polylith-no-admite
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

# core deja de importar models: se corta el ciclo core-models que Polylith no admite

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Para el corte en componentes Polylith (tarea piloto), core y models no pueden depender uno del otro. models usa core en 4 lugares (yaml_text, rules_language.predicate_parser) y core usa models en uno solo: src/sldb/core/renderer.py importa StructuredNLDoc solo para anotar tipos. Pasar esa importación a un bloque TYPE_CHECKING (con from __future__ import annotations), o si se usa en tiempo de ejecución, mover renderer.py a models. Que tools/check_layers.py cuente un ciclo menos y que ningún módulo de src/sldb/core importe sldb.models en ejecución; agregar un test que lo fije.

## Scope

_State what is in scope and what is out of scope._

src/sldb/core/renderer.py (o su traslado), un test de arquitectura, contracts/layers.toml solo si cambia el conteo.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/test_clean_code_rules.py tests/core

## Done When

_Name the observable condition that makes the task complete._

Ningún módulo de sldb.core importa sldb.models fuera de TYPE_CHECKING; check_layers cuenta un ciclo menos que en main
