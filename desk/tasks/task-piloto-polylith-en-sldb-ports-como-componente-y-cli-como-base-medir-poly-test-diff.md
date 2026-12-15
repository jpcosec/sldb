---
sldb:
  by: agent
  at: '2026-12-15T03:36:43Z'
  authority: generated
  via: create_document
id: task-piloto-polylith-en-sldb-ports-como-componente-y-cli-como-base-medir-poly-test-diff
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

# Piloto Polylith en sldb: ports como componente y cli como base, medir poly test diff

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

JP aprobó (2026-12-15) probar python-polylith en sldb con estructura real, no como vista. Piloto: workspace.toml con namespace sldb y theme loose; mover src/sldb/ports a components/sldb/ports y src/sldb/cli a bases/sldb/cli sin cambiar ningún import (sldb.ports y sldb.cli siguen igual); el resto queda en src/sldb. Empaquetado e instalación editable siguen funcionando (hatch-polylith-bricks u otra vía documentada de python-polylith). Medir: poly info, poly check, y cuánto corre poly test diff tras tocar solo ports frente a la suite entera. Si la mezcla (bricks + src/sldb) no funciona con python-polylith, parar y reportar por qué, sin forzar.

## Scope

_State what is in scope and what is out of scope._

workspace.toml, pyproject.toml (build), components/sldb/ports, bases/sldb/cli, contracts/layers.toml y tools/check_*.py (rutas), tests que lean rutas de src/sldb; un .md en docs/architecture/polylith-piloto.md con lo medido y la propuesta de cortes (9 componentes + 4 bases; luego api partida en documents, edges, anchors, tags, rules, views, schema, stores; ciclo core↔models a cortar).

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q -n 4 tests/ports tests/cli tests/test_clean_code_rules.py

## Done When

_Name the observable condition that makes the task complete._

uv pip install -e . y sldb --help funcionan con ports y cli movidos; poly check pasa; el .md trae los tiempos de poly test diff tras un cambio en ports contra la suite entera
