---
sldb:
  by: agent
  at: '2026-12-12T09:50:19Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: specir
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-12T06:46:54'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-12T06:50:14'
# why the note was acknowledged; empty when no reason was given
ack_reason: 'Pasa a tarea: el resolver de vistas dibuja aristas de campos de referencia'
# conversation thread/message the note came from, e.g. #hilo/1234
---

# El resolver de vistas no dibuja aristas de campos de referencia (solo RelationDocs)

_Describe the incoming message with enough evidence to triage._

Al sembrar la notación de capas de specIR (specir 2bcff4d) y resolver una vista sobre el blog de ejemplo con sldb.api (evaluate_projection_view), la arista que sale de un campo de referencia (StateDoc.entity, link state-of de la notación) no se dibuja: el resolver solo dibuja RelationDocs. La notación declara el link y el documento tiene la referencia, pero la vista queda sin esa arista. Pedido: que el resolver de vistas dibuje también las aristas de campos de referencia cuando la notación tiene un link para ellas (o decir cómo se declara). Test en specir: tests/test_layers_notation.py lo deja asertado y comentado.
