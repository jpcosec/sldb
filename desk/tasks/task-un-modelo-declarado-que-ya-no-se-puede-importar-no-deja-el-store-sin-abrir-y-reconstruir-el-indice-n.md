---
sldb:
  by: agent
  at: '2026-12-12T18:55:42Z'
  authority: generated
  via: create_document
id: task-un-modelo-declarado-que-ya-no-se-puede-importar-no-deja-el-store-sin-abrir-y-reconstruir-el-indice-n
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

# Un modelo declarado que ya no se puede importar no deja el store sin abrir, y reconstruir el índice no se bloquea a sí mismo

## Rationale

_Explain why this task exists or the business driver behind it._

UIs/marcado declara deskops.models:RoutineDoc, ConditionDoc y ChecklistDoc sin origin (modelos que deskops retiró). Con su índice viejo, cualquier apertura reconstruye el índice desde la declaración: build_index -> apply_models -> add_model -> open_store -> store_exists abre otra conexión SQLite mientras la reconstrucción tiene la escritura, y falla con 'database is locked'; detrás, add_model revienta con 'Attribute RoutineDoc not found'. Así ni deskops desk migrate (que quita esos modelos con remove_model) puede abrir el store. Reproducido el 2026-12-12 en una copia de marcado, sin otros procesos.

## Goal

_Describe the concrete result this task must produce._

Al reconstruir el índice, un modelo declarado cuyo model_ref no importa se salta con un aviso nombrado (build/model-missing, como build/link-missing) y el store abre con el resto; y add_model dentro de una reconstrucción usa el store que se está construyendo, sin abrir otra conexión.

## Scope

_State what is in scope and what is out of scope._

Entra: el aviso y el salto en apply_models, el uso del contexto de construcción en add_model/open_store, y tests sintéticos de los dos casos. No entra: migrar marcado (lo hace su dueño con deskops desk migrate).

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/api/stores/apply_declaration.py, src/sldb/api/model_registry/add_model.py, src/sldb/api/stores/index_build.py

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/store/test_stores_build.py tests/store/test_sqlite_index.py

## Done When

_Name the observable condition that makes the task complete._

Test: un store con índice viejo cuya declaración nombra un model_ref inexistente abre, avisa build/model-missing y registra los demás; remove_model lo quita después. Test: una reconstrucción que aplica un modelo local no termina en 'database is locked'. Fallan sin el cambio.
