---
sldb:
  by: agent
  at: '2026-11-30T15:50:28Z'
  authority: generated
  via: create_document
id: task-reporte-determinista-de-gobernabilidad-por-modulo-de-sldb-metricas-de-radon-y-lizard-mas-tres-detect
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

# Reporte determinista de gobernabilidad por módulo de sldb: métricas de radon y lizard más tres detectores de AST

## Rationale

_Explain why this task exists or the business driver behind it._

JP, 2026-11-30: saber sin leer el código a mano qué módulos deberían ser clase más métodos, clase más herencia o recibir sus dependencias, y cuáles están mejor que otros. Plan y medición inicial en desk/drawer/plans/medir-gobernabilidad/README.md.

## Goal

_Describe the concrete result this task must produce._

Un comando de solo lectura que imprime, por módulo de contracts/layers.toml, complejidad, índice de mantenibilidad, funciones con 5 y 8 parámetros o más, cohesión de clases y los detectores D1 (parámetros repetidos), D2 (despacho por tipo) y D3 (recursos en el fondo), con la misma salida para la misma entrada.

## Scope

_State what is in scope and what is out of scope._

Dentro: el reporte y sus tests con entradas fijas. Fuera: convertirlo en puerta que falle (lo decide la sesión dueña de tools/check_axes.py) y cambiar código de producción por lo que el reporte encuentre.

## Implementation Path

_Outline the expected implementation route or affected surface._

Seguir desk/drawer/plans/medir-gobernabilidad/README.md: las herramientas ya están instaladas (radon, lizard, cohesion, jscpd); las definiciones de D1, D2 y D3 están en la sección 'Lo que falta construir'. Antes de agregar un comando nuevo, ver si cabe como modo de tools/check_axes.py y coordinarlo con su sesión dueña.

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/test_governability_report.py
- bash tools/check.sh --fast

## Done When

_Name the observable condition that makes the task complete._

El reporte corre sobre src/sldb, sus cifras de complejidad y parámetros coinciden con las del README para el mismo commit, y cada detector tiene un test con un archivo de entrada fijo que muestra un caso que lo dispara y uno que no.
