---
sldb:
  by: agent
  at: '2026-12-12T14:47:32Z'
  authority: generated
  via: create_document
id: task-rewrite-references-valida-solo-los-campos-que-reescribe-un-tag-ajeno-ya-presente-en-el-documento-que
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

# rewrite_references valida solo los campos que reescribe: un tag ajeno ya presente en el documento que refiere no tumba la reescritura

## Rationale

_Explain why this task exists or the business driver behind it._

Al retirar o mover un documento, deskops reescribe sus referencias con sldb. Si un documento que lo refiere ya tenía un tag de un namespace no declarado (de otro desk o anterior a la declaración), la regla on_write de tags rechaza todo el documento por algo que la reescritura no tocó. El ember de deskops lo esquivó editando el frontmatter a mano en deskops/services/references.py (rechazado: reimplementa sldb).

## Goal

_Describe the concrete result this task must produce._

rewrite_references (y la retarget/remoción de referencias) aplica las reglas on_write solo a lo que cambia, o tolera los hallazgos que el documento ya tenía antes de la reescritura.

## Scope

_State what is in scope and what is out of scope._

Entra: el criterio en sldb (hallazgos nuevos frente a preexistentes en las reglas on_write durante una reescritura de referencias) y su test. No entra: declarar los namespaces faltantes de ningún desk.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/api/edges/rewrite_references.py, src/sldb/api/rules

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/api/test_rewrite_references.py tests/api/test_rules.py

## Done When

_Name the observable condition that makes the task complete._

Test sintético: un documento con un tag de namespace no declarado refiere a otro; retirar o mover el referido reescribe la referencia y conserva el tag; un tag inválido introducido por la propia escritura sigue rechazado. Falla sin el arreglo.
