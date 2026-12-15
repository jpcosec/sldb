---
sldb:
  by: agent
  at: '2026-12-15T22:30:55Z'
  authority: generated
  via: create_document
id: task-la-puerta-de-anillos-y-las-librerias-de-check-axes-vuelven-a-pasar-tras-polylith-sin-esconder-deuda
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

# La puerta de anillos y las librerías de check_axes vuelven a pasar tras Polylith sin esconder deuda nueva

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

test/project/test_check_axes_anillos.py tiene 2 fallos en main desde el paso a Polylith (test_real_repo_gates_pass: 64 imports 'hacia un anillo externo nuevo, fuera de la lista de deuda', p. ej. anchors/__init__.py -> anchors.anchors_covering; test_real_repo_declares_every_import_between_libraries: imports entre librerías sin declarar, p. ej. admin_del_store -> analisis_de_grafo, notacion -> modelos). Los módulos cambiaron de ruta (components/, bases/, paquetes nuevos anchors, edges, views, stores) y contracts/anillos_deuda.toml y los ejes de contracts/layers.toml siguen con claves y fronteras de antes. Hacer: comparar con la puerta corrida en c24ab8749 (antes de Polylith). Lo que ya era deuda allí se re-enlaza a la ruta nueva con el mismo conteo. Un import entre archivos del mismo paquete nuevo que la puerta trata como externo es un error del mapeo y se arregla en el mapeo, no en la deuda. Lo verdaderamente nuevo se lista en el informe y se corta si es chico, o se declara con su motivo. Nunca regenerar la deuda entera con write_debt para hacer pasar el test.

## Scope

_State what is in scope and what is out of scope._

tools/check_axes.py, contracts/anillos_deuda.toml, contracts/layers.toml y, si hace falta, imports chicos; sin cambiar comportamiento.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q test/project/test_check_axes_anillos.py test/project/test_clean_code_rules.py && python tools/check_layers.py && python tools/check_axes.py

## Done When

_Name the observable condition that makes the task complete._

test_check_axes_anillos.py pasa entero; el informe lista cada entrada de deuda re-enlazada (ruta vieja -> nueva, mismo conteo) y cada import nuevo con lo que se hizo; check_layers y check_axes en PASS
