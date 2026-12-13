---
sldb:
  by: agent
  at: '2026-12-13T03:23:51Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: specir
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-12T13:18:22'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-13T00:23:50'
# why the note was acknowledged; empty when no reason was given
ack_reason: Pasa a tarea en el desk de sldb
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Lo que falta en la vista resuelta para que los exportes de texto de specIR dejen su IR

_Describe the incoming message with enough evidence to triage._

specIR migra sus exportes de texto a sldb.api.resolve_view (PlantUML de componente, estado, despliegue y secuencia ya lee la vista: specir ember/text-exports-view 20d504c). Lo que la vista no trae y bloquea el resto: (1) Clase: los compartimentos llegan con name/type/params/returns, sin visibility, static ni abstract (ni sus defaults); los exportes de clase de Mermaid y PlantUML los necesitan. (2) Actividad: los groups (label, tone, detail) no llegan como nodos de la vista; sin eso el export BPMN (del que depende ftcourier) no puede migrar. (3) Matriz: el depth de cada fila y los spans por etapa no son directos; ¿se derivan de los links occupies entre varias vistas o la vista podría traerlos? (4) Componente: el style resuelto trae fill y stroke pero no el color de fuente (font) de style.kinds.
