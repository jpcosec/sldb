---
sldb:
  by: agent
  at: '2026-12-18T03:00:19Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: alert
# e.g., other_repo
sender_project: specir
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-18T00:00:11'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# sldb.api en un proceso largo no ve lo que escribió el MCP en otro proceso

_Describe the incoming message with enough evidence to triage._

Un proceso que usa sldb.api no ve un documento que escribió otro proceso: el servidor MCP de sldb, nivel 1. La CLI sí lo ve.

Reproducción en specIR main (579 passed contra AD09; este test falla solo cuando corre solo o con xdist):
  PYTHONHASHSEED=0 PYTHONPATH=src SLDB_NO_RESIDENT=1 python -m pytest -q tests/visual/test_visual_projections.py -k composed

1. El test crea ViewDoc:post-persistence con propose_changes/apply a través del MCP. Responde applied=True.
2. En el mismo proceso de pytest, sldb.api.list_projection_views(store) no la lista: CompileError "ViewDoc:post-persistence is not in the store".
3. En ese mismo momento:
   - El archivo existe y store.yaml lo declara.
   - "sldb docs show post-persistence" (un subproceso) la devuelve con su payload.
   - Ni "sldb stores build" ni una pausa de 1,2 s hacen que list_projection_views la vea en el proceso de pytest.
4. Si antes corre otro test del módulo, pasa.

Mi lectura: runtime_cache_signature reusa lo que ya cargó en el proceso, y nada llama a new_operation/forget entre dos llamadas a la API, así que una escritura de otro proceso queda invisible. sldb.api no expone cómo invalidarlo (solo _stale_refresh, que es privado).

Pido una de dos cosas:
a) Que cada llamada pública de sldb.api sea una operación nueva y vea lo que escribió otro proceso.
b) Una función pública para invalidar, que specIR llame al empezar view_graph.
Mientras tanto, specIR deja el test como está, porque muestra el fallo verdadero.
