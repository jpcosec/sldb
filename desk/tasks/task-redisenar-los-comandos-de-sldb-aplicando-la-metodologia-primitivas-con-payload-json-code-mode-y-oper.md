---
sldb:
  by: agent
  at: '2026-11-30T05:00:42Z'
  authority: generated
  via: save_document_payload
id: task-redisenar-los-comandos-de-sldb-aplicando-la-metodologia-primitivas-con-payload-json-code-mode-y-oper
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on:
- task-disenar-el-modelo-semantico-del-grafo-ontologia-en-el-kernel-previa-a-los-plugins-y-como-se-implemen
pills: []
files: []
pointers: []
task_type: task.docs
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# Rediseñar los comandos de sldb aplicando la metodología: primitivas con payload JSON, code mode, y operación y búsqueda aparte

## Rationale

_Explain why this task exists or the business driver behind it._

JP, 2026-11-30: la CLI no se reutiliza, se rediseña entera. El code mode de fastmcp y el payload JSON para documentos y modelos dejan solo operaciones primitivas; instalación y salud salen a setup o make; operación (doctor, mutaciones, git) se ordena y se automatiza; la búsqueda hoy no se usa bien. Va después del refactor, en concordancia con kimun y con apoyo del concilio.

## Goal

_Describe the concrete result this task must produce._

Un catálogo de operaciones primitivas aprobado por JP, con su ficha de contrato cada una, válido para sldb y para kimun, más las listas de lo que sale de la CLI y las recetas de composición.

## Scope

_State what is in scope and what is out of scope._

Aplicar los nueve pasos de docs/spec/mecanismos/metodologia-rediseno-de-comandos.md. No se implementa nada: el servidor fastmcp, la CLI nueva y el borrado de lo viejo son tareas que se crean después de que JP apruebe el catálogo. No empieza hasta que se cumplan las tres condiciones de 'Cuándo se aplica': reparto de módulos revisado (contracts/modulos_por_revisar.toml vacío), test de uso completo de la CLI (ya existe, tests/cli/test_cli_full_use.py) y catálogo de operaciones de kimun publicado. Reemplaza el enfoque de la tarea 'la CLI expone solo las operaciones de la taxonomía' si JP aprueba el catálogo.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python tools/check_claims.py
- python -m pytest tests/cli/test_cli_full_use.py -q

## Done When

_Name the observable condition that makes the task complete._

Existen el catálogo de primitivas como datos declarados, las cuatro listas (instalación y salud, operación, búsqueda, lo que muere), las recetas, el cruce con kimun y el informe del concilio; JP aprobó o corrigió el catálogo.
