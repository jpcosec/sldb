---
sldb:
  by: agent
  at: '2026-12-14T19:24:11Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: specir
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-14T16:19:26'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-14T16:24:07'
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# exportar vistas compuestas de un store a un sitio HTML estático (wiki de antonia-lab)

_Describe the incoming message with enough evidence to triage._

Reenvío desde specir un pedido de antonia-lab (nota 20261214-161842-suggestion-specir-renderiza-vistas-compuestas-de-sldb-a-un-sitio-html-est-tico-la-wiki-de-antonia-lab): publicar su wiki (store docs/diseno/.sldb, vistas portada y pagina-<tipo> con param doc) como sitio HTML estático regenerable con un comando: una página por documento (ficha, cuerpo Markdown, enlaces entre páginas, qué enlaza aquí desde edges referrers, índice de búsqueda estático) con los diagramas que la vista ya resuelve incrustados. No lo toma specIR: por la decisión specir-es-un-plugin-de-sldb, specIR no dibuja ni tiene interfaz, y su propio catálogo HTML se está retirando hacia la composición de surface. Encaja en surface: es exportar una composición entera a archivos estáticos (lo mismo que pide el retiro del catálogo de specIR). Tarea que lo espera: antonia-lab desk/tasks/task-wiki-la-wiki-se-publica-como-sitio-html-legible-desde-sus-vistas-y-se-regenera-con-un-comando.md; referencia visual: antonia-lab plataforma/wiki-ui (lee /views/portada, /document/segments, /render y /edges/referrers de sldb serve).
