---
sldb:
  by: agent
  at: '2026-12-15T04:28:40Z'
  authority: generated
  via: create_document
id: task-sldb-pasa-entero-a-polylith-9-componentes-4-bases-y-los-tests-por-brick-sin-el-parche-de-pkgutil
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

# sldb pasa entero a Polylith: 9 componentes, 4 bases y los tests por brick, sin el parche de pkgutil

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

JP aprobó (2026-12-15) la migración completa tras el piloto (rama ember/polylith-pilot 6baefe25b, docs/architecture/polylith-piloto.md). Partir de esa rama. Mover todo src/sldb a bricks con namespace sldb y theme loose: componentes ports, code, notations, core, models, runtime, store, links, api; bases cli, mcp, resident, selfdoc; examples, assets y templates quedan como datos del proyecto (dentro del brick que los use o en una carpeta de recursos incluida en el paquete). Ningún import cambia. Quitar src/sldb y el pkgutil.extend_path. Los tests se ordenan por brick en la estructura que python-polylith reconoce (test/components/sldb/<brick>, test/bases/sldb/<base>); los de arquitectura y los que cruzan bricks quedan en una carpeta de proyecto. Ajustar workspace.toml, pyproject (hatch-polylith-bricks, package data), tools/check_layers.py y check_axes.py, check.sh, contracts, tests que leen rutas, CI. Medir con poly test diff que un cambio en ports selecciona solo los tests de ports y de quien dependa de ports. No partir api en esta tarea (es la siguiente). No integrar: dejar la rama lista.

## Scope

_State what is in scope and what is out of scope._

Todo el árbol de sldb salvo desk/ y .sldb/; docs/architecture/polylith-piloto.md actualizado con lo medido.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q -n 4 && poly check && poly test diff

## Done When

_Name the observable condition that makes the task complete._

No queda src/sldb; uv pip install -e . y el wheel funcionan; poly check pasa viendo los 13 bricks; poly test diff tras tocar ports selecciona un subconjunto; la suite entera da los mismos fallos que origin/main; check_layers y check_axes dan lo mismo que en main
