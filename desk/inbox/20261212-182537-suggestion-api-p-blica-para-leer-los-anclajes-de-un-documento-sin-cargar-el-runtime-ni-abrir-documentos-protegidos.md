---
sldb:
  by: agent
  at: '2026-12-12T21:26:20Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: graph_ui
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-12T18:25:37'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-12T18:26:16'
# why the note was acknowledged; empty when no reason was given
ack_reason: pasado a tarea en el desk de sldb
# conversation thread/message the note came from, e.g. #hilo/1234
---

# API pública para leer los anclajes de un documento sin cargar el runtime ni abrir documentos protegidos

_Describe the incoming message with enough evidence to triage._

graph_ui muestra en el inspector del workspace los CodeAnchorDoc que cubren un documento con su estado y la cobertura por fuente (rama ember/inspect-anchors, ed68de03, sin integrar). check_anchors/anchors_resolve de sldb.api no sirven ahí: cargan todo el runtime y abren documentos que el workspace protege antes de pasar por sus guardias (lo caza test_no_file_is_opened_before_or_instead_of_its_guards). El ember resolvió con internos, que graph_ui prohíbe (test_refresh_path_has_no_sldb_store_import): sldb.store.semantic_tags.payload_tags, sldb.store.io.load_semantic_dag, sldb.store.semantic_dag_graph.dag_graph, más sldb.api.anchors.check_anchors.check_one, sldb.api.anchors.tag_reach.tag_reach y sldb.models.code_ref.parse_code_ref por submódulo. Pedido: exponer en sldb.api (por ejemplo sldb.api.anchors) (1) los anclajes que cubren un documento (directo o por tag en el DAG) a partir del índice, sin leer cuerpos; (2) el estado de UN anclaje dado su payload y la fuente ya leída por quien llama (check_one público); (3) los tags de un payload y el alcance de un tag en el DAG semántico. Así el consumidor lee cada archivo solo después de sus propias guardias.
