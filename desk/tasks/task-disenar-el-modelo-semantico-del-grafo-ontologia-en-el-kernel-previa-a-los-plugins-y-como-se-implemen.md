---
sldb:
  by: agent
  at: '2026-11-30T05:00:06Z'
  authority: generated
  via: create_document
id: task-disenar-el-modelo-semantico-del-grafo-ontologia-en-el-kernel-previa-a-los-plugins-y-como-se-implemen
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
task_type: task.docs
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# Diseñar el modelo semántico del grafo (ontología en el kernel, previa a los plugins) y cómo se implementa en kimun

## Rationale

_Explain why this task exists or the business driver behind it._

JP, 2026-11-30: sldb es documentos y grafos; los documentos tienen modelo (plantilla y campos) y el grafo no. El modelo del grafo es una ontología, con lenguaje estándar: se comprueba con SHACL y se consulta con SPARQL/OWL (ejemplo funcionando: https://onto-explorer.codesupreme.ai/). Tiene que ser parte de los plugins y previo a ellos. JP prefiere que el agente de sldb vea cómo implementarlo en kimun, que kimun lo vea por su lado, y que después se comparen.

## Goal

_Describe the concrete result this task must produce._

Un diseño escrito de cómo el kernel declara, comprueba y consulta el modelo semántico del grafo, visto sobre el código de kimun, listo para comparar con el diseño independiente del agente de kimun.

## Scope

_State what is in scope and what is out of scope._

Va después del refactor a módulos y antes del rediseño de comandos. Cubre: (1) el lenguaje para declarar clases, propiedades y equivalencias en el kernel, y su relación con RDF/RDFS/OWL/SKOS, SHACL, SPARQL y PROV-O; (2) el vocabulario de base que acompaña al kernel; (3) qué es un plugin: su ontología primero, y sus modelos de documento como proyección de las clases; (4) qué pasa con lo que sldb ya registra (tag_namespaces, DAG semántico, equivalencias, RelationTypeDoc, predicados, RuleDoc, semantic-export) y con los tres vocabularios del tipo de enlace; (5) cómo se implementa sobre kimun: proposiciones, relation, def-type, isa, Datalog, check de declaraciones; (6) qué deja de ser documento y pasa a ser nodo tipado. Es diseño: no se implementa. El diseño de kimun se hace aparte y no se lee antes de terminar el propio; después se comparan y la comparación va a JP. Actualiza docs/spec/principios/fundamentos.md (fuentes), docs/spec/estructuras.md (el par semántico de Modelo) y docs/spec/mecanismos/modulos.md solo como propuesta marcada, hasta que JP decida.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python tools/check_claims.py

## Done When

_Name the observable condition that makes the task complete._

Existe docs/spec/mecanismos/modelo-semantico.md con el diseño y sus puntos abiertos; existe la comparación con el diseño de kimun; JP decidió o corrigió.
