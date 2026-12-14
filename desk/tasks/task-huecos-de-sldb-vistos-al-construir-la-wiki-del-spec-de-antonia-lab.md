---
sldb:
  by: agent
  at: '2026-12-14T20:44:43Z'
  authority: generated
  via: create_document
id: task-huecos-de-sldb-vistos-al-construir-la-wiki-del-spec-de-antonia-lab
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

# Huecos de sldb vistos al construir la wiki del spec de antonia-lab

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Nota desk/inbox/20261211-161416 (antonia-lab), varios huecos: (1) models show --format json sin docstring, required, tipo completo por campo, __reference_models__ ni atributos de clase; (2) el índice y las vistas no proyectan listas de objetos ni dicts; (3) notations view --projection da nodos y aristas, no un spec que specIR renderice; (4) en una plantilla, la última sección rev,markdown antes del cuerpo se traga el cuerpo. Primero confirmar cuáles siguen vigentes contra main; cada uno que siga, con su test.

## Scope

_State what is in scope and what is out of scope._

src/sldb; un test sintético por hueco vigente.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/api

## Done When

_Name the observable condition that makes the task complete._

Cada hueco vigente tiene un test que fallaba y pasa; los que ya no se reproducen quedan anotados en el cierre
