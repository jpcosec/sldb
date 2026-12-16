---
sldb:
  by: agent
  at: '2026-12-16T13:31:36Z'
  authority: generated
  via: create_document
id: task-una-direccion-se-parsea-se-imprime-en-forma-canonica-y-las-escrituras-viejas-se-normalizan-a-ella-ad
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on:
- task-la-gramatica-de-direcciones-tiene-su-contrato-escrito-y-sus-casos-de-especificacion-ad01
pills: []
files: []
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
from_drawer: desk/drawer/plans/direccion-unica-estructural-y-semantica/dag.yaml
---

# Una dirección se parsea, se imprime en forma canónica y las escrituras viejas se normalizan a ella (AD02)

## Rationale

_Explain why this task exists or the business driver behind it._

Plan direccion-unica-estructural-y-semantica, nodo AD02 (JP 2026-12-16 'dale con lo del drawer').

## Goal

_Describe the concrete result this task must produce._

Un módulo de la capa store con el tipo dirección: parsear la forma canónica, imprimirla, y normalizar a ella las cuatro escrituras viejas (st.{Modelo}.doc.campo, docs/Modelo/doc/campo, Modelo:nombre, sldb://...).

## Scope

_State what is in scope and what is out of scope._

components/sldb/store/ y sus tests; sin tocar ningún llamador. Expuesto en sldb.api (parse_address, format_address) con su fila en docs/architecture/command-taxonomy.md.

## Implementation Path

_Outline the expected implementation route or affected surface._

Tipo inmutable (pydantic o dataclass frozen) con store, espacio (st/se), modelo, documento, camino de campos, sección y campo de modelo; parse/format; normalize_legacy. Los xfail de AD01 pasan a verdes.

## Validation

_List the checks required before this task can close._

- test/components/sldb/store/test_address_grammar_spec.py
- test/components/sldb/api/test_api_surface_contract.py

## Done When

_Name the observable condition that makes the task complete._

El test de especificación está en verde sin xfail; cada escritura vieja de la tabla normaliza a su canónica; una dirección mal formada es un error que la nombra.
