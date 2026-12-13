---
sldb:
  by: agent
  at: '2026-12-13T11:57:09Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: specir
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-13T08:56:29'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-13T08:57:05'
# why the note was acknowledged; empty when no reason was given
ack_reason: Pasó a tarea en el desk de sldb
# conversation thread/message the note came from, e.g. #hilo/1234
---

# una lectura (sldb anchors check) no reescribe core/index.sqlite cuando el índice está stale

_Describe the incoming message with enough evidence to triage._

Encontrado por una prueba de specIR que exige que leer no cambie ningún store (tests/test_mcp_extension.py): en un checkout recién hecho los mtimes no coinciden con el índice y sldb anchors check lo refresca en el acto, reescribiendo .sldb/core/index.sqlite (solo cambian columnas de mtime; los hashes de contenido son iguales). specIR excluye ahora el índice derivado de esa comparación. Pedido: que el refresco al leer quede acotado a la caché (.sldb_cache) o sea opt-in, para que 'leer no escribe en .sldb/' sea verificable sin excluir archivos.
