---
sldb:
  by: agent
  at: '2026-12-15T07:23:54Z'
  authority: generated
  via: create_document
id: task-los-facts-de-js-leen-los-tagged-templates-html-htm-como-jsx-elementos-atributos-y-handlers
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

# Los facts de JS leen los tagged templates html`...` (htm) como JSX: elementos, atributos y handlers

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Nota 20261215-042319-suggestion-code-facts-de-js-lee-los-templates-htm-html-como-jsx-elementos-atributos-y-handlers (graph_ui/specIR): src/sldb/code/ts_jsx.py saca elementos, atributos y handlers solo de JSX/TSX; los tagged templates htm (html`<button data-testid="x" onClick=${fn}>`) que usa graph_ui en sus vistas .js/.mjs no producen facts, así que specir ux extract no ve sus controles. Decidido: un tagged template cuyo tag es html (y los tags que declare el store, si ya hay configuración de code facts) se parsea como JSX y produce los mismos facts, con línea y columna en el archivo original; las interpolaciones ${...} valen como expresiones (handler, valor de atributo).

## Scope

_State what is in scope and what is out of scope._

El componente code (ts_jsx/lang_ts o un módulo nuevo para htm) y sus tests con un corpus sintético .js.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q test/components/sldb/code

## Done When

_Name the observable condition that makes the task complete._

Un archivo .js sintético con html`<button data-testid="guardar" onClick=${fn}>Guardar</button>` produce los mismos facts de elemento, atributo y handler que su equivalente JSX, con la línea correcta
