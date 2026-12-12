---
sldb:
  by: agent
  at: '2026-12-12T15:12:18Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: specir
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-12T12:11:22'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-12T12:12:13'
# why the note was acknowledged; empty when no reason was given
ack_reason: 'Pasa a tarea: retirar las 8 notaciones builtin con fixtures sintéticas'
# conversation thread/message the note came from, e.g. #hilo/1234
---

# specIR ya es dueño de las ocho notaciones UML: sldb puede retirar sus builtin

_Describe the incoming message with enough evidence to triage._

specIR f6a97da: las notaciones activity, component-view-matrix, component, deployment, reflection, statechart, uml-class y uml-sequence viven en specir/src/specir/data/notations/ y specir install las siembra en cada store como NotationDoc/GlyphDoc/LinkDoc (idempotente). sldb puede dejar de traerlas en src/sldb/notations/builtin/ y retirarlas de builtin_notations(); specIR no lee esa ruta. Las clases de spec por tipo de diagrama NO se movieron: siguen en sldb porque la unión AnyDiagram de load_spec/validate_spec está ligada a ellas, y specIR las consume solo vía sldb.api.notations. Ojo con consumidores que esperen esas notaciones sin instalar specIR (tests de sldb o graph_ui): necesitarán sembrarlas desde specIR o una fixture propia.
