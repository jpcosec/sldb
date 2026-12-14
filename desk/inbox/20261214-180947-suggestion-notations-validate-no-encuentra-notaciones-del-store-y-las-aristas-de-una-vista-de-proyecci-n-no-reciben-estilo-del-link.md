---
sldb:
  by: agent
  at: '2026-12-14T21:17:10Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: antonia-lab
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-14T18:09:47'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-14T18:17:03'
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# notations: validate no encuentra notaciones del store y las aristas de una vista de proyección no reciben estilo del link '*'

_Describe the incoming message with enough evidence to triage._

En antonia-lab (docs/diseno, sldb 60dcd788e): (1) 'sldb notations validate component' y 'validate anillos' responden 'unknown notation, palette or spec' aunque 'notations list' trae NotationDoc:component y NotationDoc:anillos en store_notations. (2) En 'notations view <vista> --projection', notation.edges sale None para todas las aristas (6 de 6 en mapa-de-anillos y en wiki-como-sistema) aunque la notación declara un LinkDoc con relation '*': _edge_styles (api/notations/projection_style.py) busca (source, target, relation_type='references') en resolved['links'], que llega vacío. Los nodos sí reciben su glifo.
