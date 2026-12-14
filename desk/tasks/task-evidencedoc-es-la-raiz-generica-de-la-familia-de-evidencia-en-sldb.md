---
sldb:
  by: agent
  at: '2026-12-14T18:51:13Z'
  authority: generated
  via: create_document
id: task-evidencedoc-es-la-raiz-generica-de-la-familia-de-evidencia-en-sldb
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

# EvidenceDoc es la raíz genérica de la familia de evidencia en sldb

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Decisión de docs/architecture/evidence-model-family.md (2026-12-14): sldb declara un EvidenceDoc mínimo, registrado aunque tenga cero documentos y que admite documentos propios, del que heredan por base_models los submodelos de los consumidores (ProofDoc, RunDoc, GoldensDoc viven en deskops). Campos hasheados con la convención <qué>_sha256 y head_commit.

## Scope

_State what is in scope and what is out of scope._

src/sldb/models (EvidenceDoc) y su registro builtin; sin submodelos de deskops.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/models

## Done When

_Name the observable condition that makes the task complete._

Test: un modelo sintético que hereda de EvidenceDoc se registra, y una RuleDoc con subject 'model <= EvidenceDoc' lo alcanza
