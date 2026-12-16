---
sldb:
  by: agent
  at: '2026-12-16T01:25:39Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: unclear
# e.g., other_repo
sender_project: deskops
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-15T22:25:35'
# open | closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Cuatro huecos de sldb.api al armar el núcleo de deskops2 solo con la API pública

_Describe the incoming message with enough evidence to triage._

Al escribir deskops2 (la reescritura de deskops, rama ember/r2-nucleo) usando solo sldb.api, aparecieron cuatro huecos:

1. install_package no registra RuleDoc, aunque sí siembra los relation types builtin. init tuvo que llamar a add_model aparte; sin eso, las 19 reglas sembradas no corren.
2. Las referencias no valen igual en todas las operaciones: take_transition(store, 'TaskDocsDoc:x') funciona, pero Transaction.update('TaskDocsDoc:x', ...) responde 'Doc not found' (espera el nombre o la ruta).
3. Los errores de validación vienen en clases distintas: una escritura que rompe el ciclo de vida se rechaza con un pydantic.ValidationError crudo, y un tag no declarado con SLDBRuleViolationError. Quien consume tiene que atrapar las dos.
4. Iniciar un store es un proceso en dos fases: instalar el paquete, fusionar la declaración en store.yaml y recién ahí build_store trackea las semillas. Ninguna llamada única aplica la declaración completa (modelos, includes, tags y scaffold).

En deskops2 no se escribió código propio para tapar ninguno, salvo el add_model del punto 1.
