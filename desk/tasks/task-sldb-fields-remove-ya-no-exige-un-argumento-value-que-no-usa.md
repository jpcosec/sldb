---
sldb:
  by: agent
  at: '2026-12-11T23:03:38Z'
  authority: generated
  via: create_document
id: task-sldb-fields-remove-ya-no-exige-un-argumento-value-que-no-usa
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

# sldb fields remove ya no exige un argumento value que no usa

## Rationale

_Explain why this task exists or the business driver behind it._

El parser pide `value` posicional para create, update, remove y append por igual (src/sldb/cli/parsers/fields.py, _cruds), pero mutate_field ignora args.value en modo remove (src/sldb/cli/commands/fields_mutate.py:21, deep_delete sin _value), así que quien llama tiene que inventar un valor para borrar un campo.

## Goal

_Describe the concrete result this task must produce._

`sldb fields remove docs/<Doc>/<field>` borra el campo sin pedir value; create, update y append lo siguen pidiendo.

## Scope

_State what is in scope and what is out of scope._

Entra: el parser de fields y el comando remove. No entra: cambiar create/update/append ni deep_delete.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/cli/parsers/fields.py, src/sldb/cli/commands/fields_mutate.py

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/cli/test_cli_full_use.py

## Done When

_Name the observable condition that makes the task complete._

Un test de CLI borra un campo con `fields remove` sin value y el --help de remove ya no lista value.
