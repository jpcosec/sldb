---
# unclear | suggestion
kind: unclear
# e.g., other_repo
sender_project: deskops
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-09T17:42:35'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-10T16:59:22'
# why the note was acknowledged; empty when no reason was given
ack_reason: 'Es intencional y funciona: un ancla pinneada sí deja arista references
  (sin el @sha256) cuando su sujeto existe. En el desk de deskops las 58 aristas son
  exactamente los recibos cuya tarea sigue viva; los otros 947 apuntan a tareas que
  el cierre borró. Para las tarjetas del board la arista existe, así que la vista
  puede traer los recibos con un edge in por el campo subject.'
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Los recibos anclados con @sha256 no generan arista hacia su sujeto

_Describe the incoming message with enough evidence to triage._

En el desk de deskops hay 1156 ReviewDoc y solo 58 aristas references de ReviewDoc a su tarea: los recibos cuyo subject (un __doc_anchors__) está pinneado como doc:Model:name@sha256:... no dejan arista en el índice. Las reglas los leen igual por ^subject, pero una ViewDoc no puede traerlos con edges {relation: subject, direction: in}: deskops 638df6a6f los selecciona como sección (model ReviewDoc, where kind = evidence) y los agrupa por subject en Python. ¿Es intencional que un ancla pinneada no sea arista? Si no, con la arista el board los trae con un edge in y deskops borra ese agrupado.
