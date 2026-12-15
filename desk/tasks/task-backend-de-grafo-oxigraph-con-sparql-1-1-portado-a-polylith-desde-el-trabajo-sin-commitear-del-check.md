---
sldb:
  by: agent
  at: '2026-12-15T19:55:11Z'
  authority: generated
  via: create_document
id: task-backend-de-grafo-oxigraph-con-sparql-1-1-portado-a-polylith-desde-el-trabajo-sin-commitear-del-check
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

# Backend de grafo Oxigraph con SPARQL 1.1, portado a Polylith desde el trabajo sin commitear del checkout principal

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

JP (2026-12-15): integrar en sldb main el backend Oxigraph que otra sesión dejó sin commitear en ~/proyectos/SLDB_1/sldb sobre c26884b28 (antes de Polylith) y que quedó en stash@{0} tras un pull con autostash. Respaldo: stash0.patch (14 archivos modificados: pyproject y uv.lock con el extra rdf/pyoxigraph, contracts/layers.toml, tools/check_axes.py, graph-backend.md, current-cli-tree.md, api/graph/__init__.py, api/stores/store_declaration.py, cli graph comando y parser, store/graph/backend/__init__.py, tests/store/test_graph_backend.py) y untracked.tgz (8 nuevos: api/graph/sparql.py, store/graph/backend/{lazy_oxigraph,oxigraph_backend,rdf_iris,rdf_projection,sparql_compiler,sparql_exec}.py, tests/store/test_oxigraph_backend.py). Portarlo a la estructura actual (components/sldb/store/graph/backend, sldb.edges.graph para lo que era api/graph, bases/sldb/cli, test/components/...), con los imports y la fachada sldb.api actuales, sin from sldb import. Graph_backend oxigraph aceptado en store.yaml; pyoxigraph como extra opcional rdf.

## Scope

_State what is in scope and what is out of scope._

components/sldb/store/graph/backend, sldb.edges.graph, bases/sldb/cli (graph), la declaración del store, pyproject/uv.lock, contracts/layers.toml, tools/check_axes.py, docs/architecture/graph-backend.md, tests.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q test/components/sldb/store test/components/sldb/edges test/bases

## Done When

_Name the observable condition that makes the task complete._

Los tests de tests/store/test_oxigraph_backend.py y test_graph_backend.py, movidos a test/components, pasan con el extra rdf instalado y se saltan limpios sin él; check_layers, check_axes y poly check pasan; la suite entera da los mismos fallos
