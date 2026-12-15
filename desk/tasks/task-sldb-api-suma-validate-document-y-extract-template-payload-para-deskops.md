---
sldb:
  by: agent
  at: '2026-12-15T09:48:59Z'
  authority: generated
  via: create_document
id: task-sldb-api-suma-validate-document-y-extract-template-payload-para-deskops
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

# sldb.api suma validate_document y extract_template_payload para deskops

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Nota 20261215-064812-unclear-deskops-lo-que-falta-en-sldb-api-adem-s-de-los-13-de-ember-int-stack (tarea B de deskops, lo último que falta). (1) validate_document(model, markdown) -> (valid, details): valida un texto ya escrito contra su modelo, la misma comprobación que validate_model_input_roundtrip (message.py:552 de deskops). (2) extract_template_payload(template, markdown): la extracción por plantilla de core.template_payload.extract_payload, con otro nombre porque extract_payload ya existe para modelos. (3) documents_of_model no se agrega: sldb.api.indexed_entries(store) ya da {name, model, path} y se filtra por modelo. Cada nombre con su fila en command-taxonomy.md y un test.

## Scope

_State what is in scope and what is out of scope._

La fachada sldb.api y el componente que corresponda, command-taxonomy.md, tests en test/components/sldb/api.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q test/components/sldb/api test/project/test_command_taxonomy.py

## Done When

_Name the observable condition that makes the task complete._

validate_document y extract_template_payload se importan de sldb.api y devuelven lo mismo que los internos que reemplazan
