---
sldb:
  by: agent
  at: '2026-12-18T02:17:12Z'
  authority: generated
  via: save_document_payload
id: task-ad09-retiro-de-las-escrituras-viejas-y-de-sldb-legacy
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on:
- task-ad08-los-consumidores-migran-a-la-direccion-canonica
- task-un-comando-de-sldb-reescribe-los-source-id-y-target-id-viejos-de-los-relationdoc-a-la-direccion-cano
pills: []
files: []
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# AD09: retiro de las escrituras viejas y de sldb legacy

## Rationale

_Explain why this task exists or the business driver behind it._

Parte de direccion-unica (dag AD09). Espera a AD08.

## Goal

_Describe the concrete result this task must produce._

Quitar la normalización de las cuatro escrituras viejas, el grupo legacy y los alias en singular

## Scope

_State what is in scope and what is out of scope._

components/sldb/store, bases/sldb/cli, test/

## Implementation Path

_Outline the expected implementation route or affected surface._

Lista en la rama ad09-retire-old-spellings (4e0aa1a2d), con su suite en robocop2; entra cuando cierre specIR. Retira como entrada sldb://, st.{}, se./gse. y docs/<Modelo>/ en normalize_address, resolve_address, edges_from/edges_to/edge_node y el MCP: son un AddressError que nombra la forma canónica (components/sldb/store/address_retired.py). Decidido el 2026-12-17: Modelo:nombre se queda, porque es el export id de un documento (API y campos de referencia), no una escritura de dirección; por lo mismo, doc:Modelo:nombre en las anclas también se queda, con doc:st/... como forma preferida. Así no se rompe la lectura de stores con recibos sin migrar (graph_ui tiene 74). sldb edges canonicalize sigue leyendo las formas viejas para migrar las puntas de RelationDoc. El grupo legacy de la CLI y los alias en singular ya no existían.

## Validation

_List the checks required before this task can close._

- python -m pytest -q test/components/sldb/store test/bases/sldb/cli

## Done When

_Name the observable condition that makes the task complete._

grep de sldb://, st.{ y docs/<Modelo>/ en components/ no encuentra código que las lea; el árbol de la CLI no tiene legacy
