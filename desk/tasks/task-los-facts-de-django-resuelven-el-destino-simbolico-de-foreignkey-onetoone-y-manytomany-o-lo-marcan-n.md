---
sldb:
  by: agent
  at: '2026-12-13T06:00:50Z'
  authority: generated
  via: create_document
id: task-los-facts-de-django-resuelven-el-destino-simbolico-de-foreignkey-onetoone-y-manytomany-o-lo-marcan-n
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

# Los facts de Django resuelven el destino simbólico de ForeignKey, OneToOne y ManyToMany o lo marcan no resuelto

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Que el fact de un campo relacional de Django traiga el destino resuelto a una clase extraída cuando se pueda (texto app.Model, referencia directa, settings.AUTH_USER_MODEL con su valor literal en settings) o lo marque como no resuelto.

## Scope

_State what is in scope and what is out of scope._

Entra: el extractor de facts de Django de sldb. No entra: inventar relaciones en specIR.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/code (facts de Django)

## Validation

_List the checks required before this task can close._

- Test sintético con los tres casos (texto, referencia directa, settings) y uno no resoluble

## Done When

_Name the observable condition that makes the task complete._

En un proyecto Django sintético, Post.author = ForeignKey(settings.AUTH_USER_MODEL) con AUTH_USER_MODEL = 'accounts.User' da destino accounts.User; un destino que no se puede resolver queda marcado unresolved.
