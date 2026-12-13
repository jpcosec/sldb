---
sldb:
  by: agent
  at: '2026-12-13T03:33:49Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: graph_ui
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-13T00:29:27'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-13T00:33:44'
# why the note was acknowledged; empty when no reason was given
ack_reason: Pasa a tarea en el desk de sldb
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Resolver una selección (archivo y rango) al nodo del AST que la contiene, para código y texto, y anclar sobre ese nodo

_Describe the incoming message with enough evidence to triage._

Decisión de JP (2026-12-13, graph_ui docs/decisiones/2026-11-codigo-en-el-workspace.md): el workspace de graph_ui marca y edita código y texto con una interfaz como la de marcado y sldb/surface: el usuario selecciona sobre lo que ve (como el lector de surface, src/core/anchors.ts: cita y líneas, o como Plannotator) y por detrás la selección se traduce al AST obtenido del código o del texto, y la marca vive en ese nodo. Hoy POST /anchors pide un ref que ya nombra el símbolo; falta el paso de la selección al nodo. Pedido, genérico y en sldb.api (y en sldb serve): (1) dado un archivo y un rango (offsets o líneas y columnas), devolver el nodo del AST más interno que lo contiene con su referencia (code:<ruta>::<qualified_name> para código; para Markdown o texto, la sección o bloque), su tipo y la cadena de nodos que lo contienen; (2) anclar sobre ese nodo (lo que hoy hace record_anchor + write_anchor) aceptando la selección en vez del ref, y conservar la cita exacta del tramo; (3) después de editar el fragmento, volver a grabar el anclaje sobre el nodo resultante. Referencia, como pidió JP: kimun lee código y Markdown con un solo adaptador tree-sitter y saca el anclaje como W3C Web Annotation (oa:SpecificResource con TextQuoteSelector y FragmentSelector RFC 5147), con un paso {:in <lenguaje>} para bajar dentro de una parte (frontmatter, código con cerca), y cuánto se baja lo declara cada caso o modelo: kimun/docs/v2/17-estandares.md (filas Web Annotation y tree-sitter), src/kimun/lib/code/anchors.cljc, kernel/anchoring/declared.cljc.
