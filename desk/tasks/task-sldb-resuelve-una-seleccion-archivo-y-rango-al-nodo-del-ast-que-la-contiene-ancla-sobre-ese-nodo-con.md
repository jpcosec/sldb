---
sldb:
  by: agent
  at: '2026-12-13T03:33:38Z'
  authority: generated
  via: create_document
id: task-sldb-resuelve-una-seleccion-archivo-y-rango-al-nodo-del-ast-que-la-contiene-ancla-sobre-ese-nodo-con
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on: []
pills: []
files: []
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# sldb resuelve una selección (archivo y rango) al nodo del AST que la contiene, ancla sobre ese nodo con la cita exacta y lo regraba tras editar

## Rationale

_Explain why this task exists or the business driver behind it._

JP decidió (2026-12-13) que el workspace de graph_ui marca y edita código y texto seleccionando sobre lo que se ve; la marca vive en el nodo del AST. Hoy POST /anchors exige un ref que ya nombra el símbolo (nota 20261213-002927-suggestion-resolver-una-selecci-n-archivo-y-rango-al-nodo-del-ast-que-la-contiene-para-c-digo-y-texto-y-anclar-sobre-ese-nodo).

## Goal

_Describe the concrete result this task must produce._

sldb.api y sldb serve: (1) dado un archivo y un rango (offsets o línea y columna) devuelven el nodo del AST más interno que lo contiene, con su referencia (code:<ruta>::<qualified_name> para código, la sección o bloque para Markdown o texto), su tipo y la cadena de nodos que lo contienen; (2) anclan sobre ese nodo aceptando la selección en vez del ref y conservan la cita exacta del tramo; (3) tras editar el fragmento, vuelven a grabar el anclaje sobre el nodo resultante. El anclaje se expresa con W3C Web Annotation (TextQuoteSelector y FragmentSelector RFC 5147), como kimun.

## Scope

_State what is in scope and what is out of scope._

Entra: la resolución sobre el análisis tree-sitter que sldb ya tiene para código y el de secciones para Markdown, record_anchor/write_anchor y su ruta en sldb serve, tests sintéticos y CHANGELOG. Referencia de lectura (no tocar, congelado): kimun docs/v2/17-estandares.md filas Web Annotation y tree-sitter, y su adaptador tree-sitter. Cuánto se baja dentro de una parte (frontmatter, código con cerca) lo declara cada caso o modelo; no hay profundidad fija. Sale: la interfaz de graph_ui.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- Test sintético: una selección dentro de una función Python devuelve la función, su referencia y su cadena de contenedores
- Test sintético: una selección dentro de una sección Markdown devuelve la sección
- Test sintético: anclar por selección guarda la cita y, tras editar la función, regrabar deja el anclaje intacto sobre el nodo nuevo

## Done When

_Name the observable condition that makes the task complete._
