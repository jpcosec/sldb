---
sldb:
  by: agent
  at: '2026-12-16T13:31:15Z'
  authority: generated
  via: create_document
id: task-la-gramatica-de-direcciones-tiene-su-contrato-escrito-y-sus-casos-de-especificacion-ad01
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
from_drawer: desk/drawer/plans/direccion-unica-estructural-y-semantica/dag.yaml
---

# La gramática de direcciones tiene su contrato escrito y sus casos de especificación (AD01)

## Rationale

_Explain why this task exists or the business driver behind it._

Plan direccion-unica-estructural-y-semantica, nodo AD01; JP 2026-12-16 'dale con lo del drawer'. Sin una sola forma de nombrar las cosas no se puede cerrar la taxonomía de comandos.

## Goal

_Describe the concrete result this task must produce._

docs/addressability_model.md reescrito con la gramática del ADR docs/architecture/one-address-grammar-two-spaces.md (D1-D7): las seis formas, el prefijo de store, dirección contra ubicación, familias y comodines, y la tabla de equivalencia con las cuatro escrituras viejas (st.{Modelo}.doc.campo, docs/Modelo/doc/campo, Modelo:nombre, sldb://...).

## Scope

_State what is in scope and what is out of scope._

Solo documento y tests de especificación; ningún llamador cambia. Fuera: el parser (AD02) y el resolvedor (AD03).

## Implementation Path

_Outline the expected implementation route or affected surface._

Reescribir docs/addressability_model.md; test/components/sldb/store/test_address_grammar_spec.py con un caso por ejemplo del documento (parsear, imprimir y volver a parsear da lo mismo), marcados xfail(strict=True) hasta AD02.

## Validation

_List the checks required before this task can close._

- test/components/sldb/store/test_address_grammar_spec.py
- tools/check_claims.py PASS

## Done When

_Name the observable condition that makes the task complete._

Cada ejemplo del documento es un caso del test de especificación y el documento no nombra ninguna escritura vieja fuera de la tabla de equivalencia.
