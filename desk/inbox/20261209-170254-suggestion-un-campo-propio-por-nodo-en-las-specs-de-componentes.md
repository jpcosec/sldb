---
sldb:
  by: agent
  at: '2026-12-09T20:33:59Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion
kind: suggestion
# e.g., other_repo
sender_project: graph_ui
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-09T17:02:54'
# open | closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Un campo propio por nodo en las specs de componentes

_Describe the incoming message with enough evidence to triage._

Qué pasa: el NodeModel de las specs de componentes (sldb/models/notation/diagram_specs/component/node_model.py) es extra=forbid y solo acepta label, kind, contains, atoms, refs y href. No hay dónde poner un dato propio del nodo, por ejemplo 'dónde corre'. Por eso un layout partition-lanes (layout.by) no puede usarse con una spec de componentes: el campo por el que se parte no existe.
Consecuencia en el caso: para dibujar en carriles tuve que convertir las specs a type activity, que sí tiene partition, y aceptar sus inicio y fin obligatorios.
Pedido: aceptar partition en los nodos de componentes, o los campos x-… que StepModel ya acepta (extensions), y que lleguen al SpecNodeDoc para que layout.by los lea.
Va junto con la nota a graph_ui «Carriles a partir de las zonas cuando el diagrama es un lazo»: si graph_ui puede partir por la caja contenedora, este campo sería la alternativa explícita.
Origen: una sesión de trabajo en MEPU (heyantonia/mepu), 09-12-2026. Caso: commit db5de2c45 en dev, carpeta specs/rediseno/ (lazo-homologacion-hoy.yml, lazo-homologacion-objetivo.yml, notacion-lazo.yml). Reproducir: sldb stores init --path <dir>; sldb notations sync --notation specs/rediseno/notacion-lazo.yml --store <dir>/.sldb; sldb notations sync --notation lazo --spec <cada spec> --store <dir>/.sldb; SLDB_STORE=<dir>/.sldb graph-ui <puerto>; abrir /specs/notation.
Alcance: specIR no define modelos de spec, los importa de sldb (IR/src/specir/visual/spec_models.py: «taken from SLDB (D3), never defined here»), así que el cambio va aquí. Quien lo tome avisa a specIR: sus exportadores (mermaid, plantuml, d2) tendrán que decidir qué hacen con el campo nuevo.
