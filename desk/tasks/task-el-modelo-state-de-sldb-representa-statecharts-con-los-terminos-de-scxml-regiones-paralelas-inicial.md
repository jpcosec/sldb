---
sldb:
  by: agent
  at: '2026-12-13T03:23:50Z'
  authority: generated
  via: create_document
id: task-el-modelo-state-de-sldb-representa-statecharts-con-los-terminos-de-scxml-regiones-paralelas-inicial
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

# El modelo state de sldb representa statecharts con los términos de SCXML: regiones paralelas, inicial por compuesto, final con donedata, historia, entry y exit, transiciones internas y sin evento

## Rationale

_Explain why this task exists or the business driver behind it._

AntonIA y Chatbot_Infra piden statecharts completos y specIR tiene diferidos sus exportadores (SCXML entre ellos) hasta que el modelo state los represente (nota 20261212-184518).

## Goal

_Describe the concrete result this task must produce._

La clase de spec del diagrama state declara, con los nombres de SCXML (W3C): parallel (regiones de un compuesto), initial por compuesto, final con donedata, history shallow y deep, onentry y onexit, y transiciones type=internal y sin event; acepta claves x-* en estados y transiciones; refs y atoms de estados y transiciones llegan a la vista resuelta; la transición puede llevar el tipo de disparador y el decisor como atributos declarados.

## Scope

_State what is in scope and what is out of scope._

Entra: la clase de spec state en sldb (sus campos y validadores), la vista resuelta de state y sus tests sintéticos, el CHANGELOG. Sale: los exportadores (specIR), la notación visual de specIR, y los milestones como predicado sobre datos (se anota como pendiente si no cabe en el modelo sin inventar un lenguaje).

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- Un test sintético por construcción de SCXML, que falla sin el cambio
- Una spec state válida hoy sigue validando igual
- Tests de notaciones y vistas de sldb en verde

## Done When

_Name the observable condition that makes the task complete._
