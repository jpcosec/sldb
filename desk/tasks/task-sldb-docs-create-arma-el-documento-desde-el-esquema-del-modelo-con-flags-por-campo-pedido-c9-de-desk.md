---
sldb:
  by: agent
  at: '2026-12-11T02:30:53Z'
  authority: generated
  via: create_document
id: task-sldb-docs-create-arma-el-documento-desde-el-esquema-del-modelo-con-flags-por-campo-pedido-c9-de-desk
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on: []
pills: []
files: []
pointers:
- doc:InboxNoteDoc:20261125-143840-suggestion-c9-creaci-n-de-documentos-dirigida-por-el-esquema-del-modelo
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# sldb docs create arma el documento desde el esquema del modelo, con flags por campo (pedido C9 de deskops)

## Rationale

_Explain why this task exists or the business driver behind it._

deskops/cli/model_introspection.py (325 líneas) arma flags desde los campos pydantic; docs create ya acepta payload y describe_model_fields existe; faltan flags por campo y default y pattern (nota 20261125-143840).

## Goal

_Describe the concrete result this task must produce._

sldb docs create --model M acepta un flag por campo del modelo y FieldDescription trae default y pattern.

## Scope

_State what is in scope and what is out of scope._

Entra: los flags generados, default y pattern en FieldDescription, tests sintéticos. Sale: que deskops borre su introspección.

## Implementation Path

_Outline the expected implementation route or affected surface._

Extender el parser de docs create con los campos de describe_model_fields.

## Validation

_List the checks required before this task can close._

- test sintético de docs create por flags

## Done When

_Name the observable condition that makes the task complete._

docs create --model M --campo valor crea el documento y --help lista los campos con su default.
