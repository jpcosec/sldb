---
sldb:
  by: agent
  at: '2026-12-11T23:03:33Z'
  authority: generated
  via: create_document
id: task-los-facts-de-import-traen-la-linea-y-las-reglas-on-check-pueden-leer-atributos-de-la-arista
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

# Los facts de import traen la línea y las reglas on_check pueden leer atributos de la arista

## Rationale

_Explain why this task exists or the business driver behind it._

specIR necesita archivo:línea del import para mostrar un hallazgo, pero attrs.imports solo trae nombres de módulo (src/sldb/code/py_module.py:19) y una regla on_check no puede tener un RelationDoc como sujeto ni leer attributes de la arista en el seen del cuantificador.

## Goal

_Describe the concrete result this task must produce._

Los hechos de módulo exponen imports como {module, line} (o span equivalente) en attrs, y una cláusula on_check puede leer los atributos de la arista rel:<tipo> y tener un RelationDoc como sujeto.

## Scope

_State what is in scope and what is out of scope._

Entra: code_facts de Python (imports y nested_imports con línea) y el lenguaje de reglas para cuantificadores sobre aristas. No entra: que specIR deje de leer con ast (eso lo hace specIR cuando esto exista) ni facts de otros lenguajes.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/code/py_module.py, src/sldb/code/imports.py, src/sldb/api/rules/fixpoint.py

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/code/test_py_call_args.py tests/selfdoc/test_import_context.py

## Done When

_Name the observable condition that makes the task complete._

Un test muestra la línea de un import anidado en attrs y una regla on_check que lee attributes.sitios de una arista y reporta archivo:línea.
