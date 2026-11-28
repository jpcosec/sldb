# El contrato de ejes anterior

Clase de página: historia. Fecha: 2026-11-28. No describe lo que hay hoy.

Hasta el 2026-11-28, `contracts/layers.toml` declaraba 33 ejes en seis anillos (`0a`, `0b`,
`1`, `2`, `3`, `faces`). Esos ejes no eran módulos: eran agrupaciones por capacidad, y varios
mezclaban piezas de módulos distintos ([`reparto-completo.md`](reparto-completo.md)). En la
etapa 2 de [`plan-refactor-modulos.md`](plan-refactor-modulos.md) el contrato pasó a declarar
un eje por módulo de [`modulos.md`](modulos.md), en ocho anillos.

Aquí queda, tal cual estaba, lo que salió del contrato. Los nombres de ejes y de unidades que
aparecen son los viejos. Las rutas y cifras eran ciertas cuando se escribieron; nadie las
comprueba ya.

Qué pasó con cada tabla:

| Tabla | Qué era | Qué pasó |
|---|---|---|
| `[[axis]]` (33) | los ejes viejos, con sus notas | reemplazados por 27 ejes, uno por módulo |
| `[[unit]]`, `[[non_unit]]` | grupos de ejes que se sostenían solos, o no | reemplazados por una unidad por módulo |
| `[nucleo_min_cut]` | las aristas que había que cortar para deshacer el nudo de cinco ejes | retirada, con su comprobación en `tools/check_axes.py` (commit `c875dfd72`) |
| `[pins]` | cuántos imports de poco peso cerraban los dos nudos viejos | retirada, con la línea que la imprimía en `--units` |
| `[[axis_boundary_debt]]` | por qué el eje `grafo` viejo no era extraíble | movida aquí; nada la leía |
| `[adaptadores_recursion]` | las dos ramas dentro del eje `adaptadores` | movida aquí; nada la leía |
| `[persistencia_gap]` | lo que le faltaba a la unidad `persistencia`: versión del formato | movida aquí; nada la leía |
| `[[missing_operation]]` | una operación de lectura de índices que falta | movida aquí; nada la leía |
| `[[axis_debt]]` | dos deudas de un eje que no son imports | siguen en el contrato, con el eje nuevo en `between` |
| `[[unit_gap]]` | funciones que le faltan a cada unidad | siguen en el contrato, sobre las unidades nuevas; abajo está el texto viejo |

## `[[axis_boundary_debt]]`

Era la deuda de frontera del eje `grafo` viejo (todo `store/graph`): cuatro archivos que
convertían entre el formato del índice de aristas y el del motor.

<!-- gone -->
```toml
[[axis_boundary_debt]]
axis = "grafo"
files = ["store/graph/convert.py", "store/graph/node_view.py", "store/graph/traversal.py", "store/graph/analysis/relations.py"]
imports = ["store/edge_index", "store/models", "models"]
repair = """
El motor debería recibir nodos y aristas en su propio formato. Hoy sabe leer el
del índice. Mover la conversión al índice —que ya depende del motor— deja el
motor sin dependencias y lo vuelve extraíble de verdad.
"""
```

## `[nucleo_min_cut]`

Era el corte mínimo del nudo que formaban los ejes `contrato`, `render`, `representacion`,
`superficie` y `runtime`. La puerta comprobaba que siguiera siendo el mínimo.

<!-- gone -->
```toml
[nucleo_min_cut]
edges = 3
total_weight = 5
cuts = [
  { edge = "superficie → render", at = "core/segments/instrumented_render.py#L16", imports = "SLDBRenderer", weight = 3, note = "un render instrumentado dentro del eje de superficie: está del lado equivocado" },
  { edge = "representacion → superficie", at = "core/node_handler.py#L3", imports = "SharedNodeHandler", weight = 1, note = "una pieza de representación que conoce al que la va a manejar" },
  { edge = "contrato → runtime", at = "models/structured_doc.py#L67", imports = "extract_model_data", weight = 1, note = "es R3; import diferido" },
]
```

## `[pins]`

Eran los imports de peso 1 o 2 que sostenían los dos nudos, el del núcleo y el de operación.

<!-- gone -->
```toml
# ---------------------------------------------------------------------------
# Los alfileres
#
# 32 imports de peso 1 o 2 sostienen los dos nudos. Mientras existan, cualquier
# reorganización de carpetas es cosmética: el acoplamiento no está en la
# estructura de directorios.
#
# Precedente medido: en la Fase 0, una arista de peso 1 costaba 46 módulos.
# ---------------------------------------------------------------------------

[pins]
core_knot = 6
operation_knot = 26
note = """
Ignorando las de peso ≤2 el nudo de 11 se parte en 3, el mayor de 4. Ese 4 es la
fusión real; el resto es conveniencia acumulada.
"""
```

## `[adaptadores_recursion]`

Era la descripción de las dos ramas del eje `adaptadores` (todo `selfdoc`), que hoy está sobre
todo en el eje `codigo_a_documentos`.

<!-- gone -->
```toml
[adaptadores_recursion]
answer = "R2 existe acá"
evidence = """
Dos ramas que no comparten código de extracción: 8 archivos `python_*` que leen
el AST de Python, 7 que leen argparse y click. Lo único compartido es
`planned_document`, el contrato de salida, cuya docstring dice: «Declare the
planned-document contract shared by planning, persistence, and inspection. It
does not write files, register models, or decide which documents need saving.»
"""
subunits = [
  { id = "python-ast", files = 8, absorbs = "cambios en el AST de Python" },
  { id = "interfaz", files = 7, absorbs = "cambios en argparse y click" },
]
contract = "planned_document"
why_it_is_recursion = """
Un adaptador nuevo —otro lenguaje— se repara DENTRO de `adaptadores`: implementa
el contrato y nada más cambia. Eso es absorber su propia variedad, que es la
definición de unidad viable.
"""
```

## `[persistencia_gap]`

Era lo que le faltaba a la unidad `persistencia` para absorber un cambio de formato. Sigue
siendo cierto del código; ya no hay una unidad con ese nombre. Los archivos que nombra están
hoy en los ejes `varios_stores` y `grafo`.

<!-- gone -->
```toml
# ---------------------------------------------------------------------------
# Lo que a `persistencia` le falta para absorber su variedad
#
# Hallazgo de propuesta/09-DUDAS-CERRADAS.md: no hay versionado del formato de
# almacenamiento. La migración detecta versiones antiguas POR LA EXISTENCIA DE
# ARCHIVOS:
#
#   # store/migration_legacy_layout.py:37
#   if store_index_path(store_path).exists() or not legacy_store_index_path(...).exists():
#       return False
#
#   «si existe el archivo nuevo, o no existe el viejo, no hay nada que migrar»
#
# Eso funciona y no escala: cada formato nuevo exige una función `legacy_*_path`
# más, y que cada lector tolere ambas formas. Lo tercero escapa de la unidad, y
# ahí es donde las reglas de compatibilidad terminan viviendo en comentarios.
# ---------------------------------------------------------------------------

[persistencia_gap]
missing = "layout_version en el índice de almacén"
detection_today = "por existencia de archivos"
evidence_of_leak = """
«tolerancia a almacenes escritos antes de `field_hashes`: absent is unknown,
never no-fields» — una regla de compatibilidad de formato que vive en dos
comentarios de código, encontrada por los diagnosticadores sin saber qué era.

Con un número de versión sería una condición explícita en un solo lugar.
"""
consequence = """
`persistencia` es una unidad —produce más de lo que consume— pero no absorbe
cambios de formato: se propagan a cada lector. Es la única de las cinco unidades
a la que le falta algo además de auditoría y regulación.
"""
```

## `[[missing_operation]]`

Era una operación que falta: leer los índices de un store sin conocer la cadena de tres
lecturas. Sigue faltando.

<!-- gone -->
```toml
# ---------------------------------------------------------------------------
# Lo que falta como operación, no como diseño
# ---------------------------------------------------------------------------

[[missing_operation]]
id = "lectura-de-indices"
evidence = """
deskops/deskops/operations.py:2801 encadena tres lecturas para recorrer un
almacén: índice de almacén → índice de modelos → índice de documentos. Nadie
debería conocer esa cadena.
"""
asymmetry = """
La escritura SÍ existe como operación: `api/stores/update_store_indexes.py`.
Hay operación para escribir los índices y no para leerlos, y por eso el
consumidor bajó a `store/io`.
"""
repair = "una operación de lectura que oculte la cadena; entonces las tres funciones vuelven a ser internas"
```

## `[[unit_gap]]` con las unidades viejas

Era la lista de funciones que le faltaban a cada unidad vieja. En el contrato sigue la tabla,
sobre las unidades nuevas.

<!-- gone -->
```toml
# ---------------------------------------------------------------------------
# Lo que falta para que las unidades sean viables
#
# Las cuatro tienen ejecución —es lo que hacen— y les faltan las mismas dos
# funciones, por la misma razón: están organizadas fuera de ellas.
# ---------------------------------------------------------------------------

[[unit_gap]]
function = "auditoria"
missing_in = ["nucleo", "persistencia", "grafo", "adaptadores", "recuperacion"]
evidence = """
`tests/` tiene 3 carpetas para 24 ejes y 26 archivos sueltos en la raíz.
`tests/core/` no existe: el eje `representacion` —la idea central del sistema— no
tiene ninguna prueba que lo ejercite directamente, igual que `bitacora`.
"""
criterion = """
`tests/<unidad>/` corre sola y pasa, sin cargar las otras unidades. Hoy es
imposible: las pruebas no están agrupadas por unidad.
"""

[[unit_gap]]
function = "regulacion"
missing_in = ["nucleo", "persistencia", "grafo", "adaptadores", "recuperacion"]
evidence = """
Las tres reglas mecanizadas viven en `tests/test_clean_code_rules.py` y recorren
`src/` entero: una clase por archivo, diez líneas por función, ochenta por
archivo. Ninguna unidad tiene una regla que le aplique solo a ella.
"""
criterion = "cada unidad declara sus reglas y algo las verifica solo contra ella"
```

## Los ejes, las unidades y las deudas de eje, como estaban

La sección completa de ejes del contrato anterior, sin las tablas de arriba.

<!-- gone -->
```toml
# ---------------------------------------------------------------------------
# Ejes de capacidad
#
# Las capas de arriba responden «¿quién puede importar a quién?». Esto responde
# otra pregunta: «¿qué sabe hacer el sistema?».
#
# Son dimensiones ortogonales. Una capacidad puede repartirse entre capas, y dos
# paquetes de la misma capa pueden no tener nada que ver. El mapa completo, con
# el acoplamiento medido entre ejes, en propuesta/04-LOS-EJES.md.
#
# Cada eje declara su dependencia externa. Esa es la prueba más simple de que un
# eje es real: si una biblioteca de terceros está confinada a un eje, el eje
# tiene frontera.
#
# No todas se confinan. `pydantic` y `pyyaml` son transversales por diseño —el
# sistema entero está hecho de modelos validados— y vigilar su confinamiento
# produce decenas de falsos positivos que entierran los hallazgos reales. Se
# declaran acá como transversales para que la puerta no las persiga.
#
# Las que SÍ se confinan son las interesantes: `markdown-it-py` en superficie,
# `jinja2` en render, `networkx` en grafo y semántica. Cada una delimita un motor
# reemplazable.

[axis_external]
pervasive = ["pydantic", "pyyaml"]
confined = ["markdown-it-py", "jinja2", "networkx"]
# ---------------------------------------------------------------------------

[[axis]]
id = "superficie"
ring = "0a"
paths = ["core/ast", "core/segments", "core/handlers"]
external = ["markdown-it-py"]
does = "texto a árbol unificado; la puerta de entrada de cualquier superficie"
identity = true

[[axis]]
id = "representacion"
ring = "0a"
paths = ["core/ir", "core/contracts", "core/node.py", "core/node_handler.py"]
external = ["pydantic"]
does = "MeaningNode y SurfaceNode: significado y superficie como proyecciones ancladas"
identity = true
note = "es *la* idea del sistema; sin esto lo que queda es un conversor de formato"

[[axis]]
id = "render"
ring = "0a"
paths = ["core/renderer_engine", "core/renderer.py", "core/extractor", "core/template_extractor.py", "core/data_extractor.py", "core/template_payload.py"]
external = ["jinja2"]
does = "árbol a texto reversible; sin esto la representación es un volcado, no un lugar donde trabajar"
identity = true

[[axis]]
id = "contrato"
ring = "0b"
paths = ["models/__init__.py", "models/anchor_doc.py", "models/anchor_state.py", "models/builtin_relation_types.py", "models/cli_command_doc.py", "models/code_anchor_doc.py", "models/code_ref.py", "models/doc_anchor_value.py", "models/knowledge_surface.py", "models/knowledge_tag.py", "models/provenance.py", "models/provenance_block.py", "models/python_symbol_doc.py", "models/relation_doc.py", "models/relation_type_doc.py", "models/rule_doc.py", "models/structured_doc.py", "models/surface_doc.py", "models/transition_attributes.py", "models/field_schema"]
external = ["pydantic"]
does = "qué es un documento válido"
identity = true

[[axis]]
id = "runtime"
ring = "1"
paths = ["runtime"]
external = []
does = "la validación que une modelo con texto"
identity = true
note = """
Pequeño y de identidad: `extract_model_data` es la operación que convierte texto
en un modelo validado, que es la mitad del contrato del sistema. Un archivo de
identidad que ningún eje puede absorber sin volverse otra cosa (la configuración de
evaluación pasó a `core/renderer_engine/config.py`).
"""

[[axis]]
id = "persistencia"
ring = "0b"
paths = ["store/io", "store/models", "store/layout.py", "store/predicates.py", "store/resolver.py", "api/stores/store_location.py"]
external = []
does = "guardar, indexar, fragmentar, hashear"
identity = false

[[axis]]
id = "consulta"
ring = "0b"
paths = ["store/query_engine", "store/query.py", "api/search.py", "api/where.py"]
external = []
does = "buscar y filtrar por campo"
identity = false

[[axis]]
id = "grafo"
ring = "0b"
paths = ["store/graph"]
external = ["networkx"]
does = "recorrer, ciclos, orden, centralidad, similitud estructural"
identity = false
extractable = false
note = """
Casi extraíble, y la puerta lo precisó mejor que yo.

Afirmé que no importaba nada fuera de sí mismo. Falso: cinco archivos lo hacen
—`convert.py`, `node_view.py`, `traversal.py`, `analysis/relations.py`— y traen
`edge_index`, `store.models` y `contrato`. Mi comprobación había truncado las
rutas y vi solo los imports internos.

Lo que sí es cierto: 28 de 33 archivos son autónomos, y las cinco aristas se
concentran en la conversión entre el formato del índice de aristas y el del
motor. Eso es una frontera de adaptación, no una fusión — pero hay que cortarla
antes de llamar al eje extraíble.

Aparte: importarlo arrastra 125 módulos porque `store/__init__.py` se ejecuta
antes. Mismo defecto que R2, otra escala.
"""
```

<!-- gone -->
```toml
[[axis]]
id = "indice_de_aristas"
ring = "0b"
paths = ["store/edge_index"]
external = []
does = "derivar aristas de documentos; el constructor, no el motor"
identity = false
note = "contado junto al grafo en el primer mapa, y es un error: el motor no sabe de documentos"

[[axis]]
id = "recuperacion"
ring = "3"
paths = ["api/matching", "api/corpus"]
external = []
does = "similitud aproximada por coseno, con caché de vectores y auditoría del índice"
identity = false
note = """
Sin dependencia externa declarada porque es un PUERTO: la aplicación inyecta un
`Embedder` y sin uno degrada a `difflib`. El eje mejor diseñado del sistema, e
invisible desde las dependencias del proyecto — su diseño consiste en no tenerlas.
"""

[[axis]]
id = "bitacora"
ring = "1"
paths = ["store/journal", "store/write_journal.py"]
external = []
does = "el registro de lotes aplicados (before-image y hash posterior por documento) con que se deshace entre procesos; la cadena por hash retirada"
identity = false

[[axis]]
id = "adaptadores"
ring = "3"
paths = ["selfdoc"]
external = ["ast", "argparse", "click"]
does = "derivar documentos de código y de interfaces"
identity = false
note = "tres adaptadores derivados frente a una sola superficie autorada"

[[axis]]
id = "semantica"
ring = "0b"
paths = ["store/semantic_parents.py", "store/semantic_dag_sync.py", "store/semantic_doc_contribution.py", "store/semantic_dag_graph.py", "store/semantic.py", "store/semantic_tags.py", "store/semantic_doc_tags.py", "api/semantic"]
external = ["networkx"]
does = "jerarquía de tipos como DAG"
identity = false

[[axis]]
id = "mcp"
ring = "faces"
paths = ["mcp"]
external = ["mcp"]
does = "servir un store a un cliente MCP por stdio: lectura, propuesta y aplicación de cambios y registro de señales, sobre sldb.api"
identity = false
note = """
Transporte, como `cli`: traduce entre un agente y las operaciones de `api`, y no
contiene lógica que un programa necesite. La biblioteca `mcp` es un extra opcional
(`pip install structuredLanguageDB[mcp]`) y solo `mcp/server.py` y los módulos que
lo componen la importan; el resto del paquete y `sldb` sin el extra no la cargan.
Migrado del servidor MCP de specIR, que no tenía nada de dominio.
"""

[[axis]]
id = "enlaces"
ring = "0b"
paths = ["links"]
external = []
does = "relaciones declaradas entre documentos"
identity = false

# ---------------------------------------------------------------------------
# Deuda de ejes
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# Ejes de operación
#
# Los de arriba son motores: saben hacer una cosa con una técnica. Estos son las
# operaciones compuestas que un programa llama, y sin ellos el mapa cubría el
# 40% del sistema.
#
# Mi primer mapa los omitió porque excluí `api/` y `store/` enteros del recuento,
# y ahí vive casi todo el código. Un mapa que ignora el 60% de lo que describe no
# es un mapa.
# ---------------------------------------------------------------------------

[[axis]]
id = "op_documentos"
ring = "0b"
paths = ["api/documents", "api/actor.py", "api/segments", "store/section_doc_contribution.py", "store/section_paths.py", "store/section_rebuild.py", "store/section_sync.py", "store/documents_dirty.py", "store/documents_dirty_persist.py"]
external = ["markdown-it-py"]
note = """
`section_rebuild.py` usa `markdown-it-py` directamente, fuera del eje de
superficie. Es la única fuga de esa dependencia y vale mirarla: reconstruir las
secciones de un documento debería pedírselo al analizador, no reanalizar.
"""
does = "seguir, dejar de seguir, guardar y navegar documentos y sus tramos editables"
identity = false

[[axis]]
id = "op_modelos"
ring = "0b"
paths = ["api/model_drafts", "api/model_registry", "api/model_create", "api/schema", "store/model_origin.py", "store/model_import_root.py"]
external = ["ast"]
note = """
Usa `ast` igual que `adaptadores`, y para otra cosa: aquél LEE código para
derivar documentos, éste lo EDITA para modificar un contrato en borrador.

La puerta lo marcó como fuga y no lo es: es la misma herramienta en dos oficios.
Vale declararlo porque la próxima lectura va a dudar igual.
"""
does = "resolver, registrar, describir y editar contratos de modelo en borrador"
identity = false

[[axis]]
id = "op_almacen"
ring = "2"
paths = ["api/stores/__init__.py", "api/stores/ambiguous_document.py", "api/stores/apply_declaration.py", "api/stores/apply_findings.py", "api/stores/branch_stores.py", "api/stores/build_store.py", "api/stores/conflict_sides.py", "api/stores/declaration_sync.py", "api/stores/declare_store.py", "api/stores/declared_files.py", "api/stores/declared_includes.py", "api/stores/derived_recovery.py", "api/stores/doc_ref.py", "api/stores/doc_ref_status.py", "api/stores/doc_status.py", "api/stores/document_field_hashes.py", "api/stores/ensure_merge_driver.py", "api/stores/gitignore_lines.py", "api/stores/gitignore_policy.py", "api/stores/include_losers.py", "api/stores/include_resolution.py", "api/stores/index_commit.py", "api/stores/index_refresh.py", "api/stores/indexed_documents.py", "api/stores/init_store.py", "api/stores/judge_findings.py", "api/stores/link_store.py", "api/stores/linked_store.py", "api/stores/merge_driver.py", "api/stores/merge_driver_install.py", "api/stores/merged_includes.py", "api/stores/migrate_hash_names.py", "api/stores/migrate_layout.py", "api/stores/open_store.py", "api/stores/policy.py", "api/stores/policy_subject.py", "api/stores/read_store.py", "api/stores/rebuild_index.py", "api/stores/resolve_indexed_document.py", "api/stores/scaffold_report.py", "api/stores/scaffold_sources.py", "api/stores/scaffold_store.py", "api/stores/scan_cache.py", "api/stores/scan_rewrite_loss.py", "api/stores/scan_structural_noise.py", "api/stores/seed.py", "api/stores/store_check.py", "api/stores/store_check_summary.py", "api/stores/store_declaration.py", "api/stores/store_discovery.py", "api/stores/store_file_merge.py", "api/stores/store_findings.py", "api/stores/store_fingerprint.py", "api/stores/store_links.py", "api/stores/store_skeleton.py", "api/stores/store_surroundings.py", "api/stores/store_update_report.py", "api/stores/tag_namespace.py", "api/stores/tracked_documents.py", "api/stores/unlink_store.py", "api/stores/unread_documents.py", "api/stores/unresolvable_documents.py", "api/stores/update_store_indexes.py", "api/records", "store/ops.py", "store/export.py", "store/package_version.py", "store/catalog_reconcile.py", "store/diagnostics_models", "store/diagnostics.py", "store/field_set_drift.py", "api/journal.py"]
external = []
does = "abrir, enlazar, refrescar índices, exportar y diagnosticar un almacén"
identity = false

[[axis]]
id = "op_aristas"
ring = "0b"
paths = ["api/edges/__init__.py", "api/edges/apply_effects.py", "api/edges/builtin_relation_writes.py", "api/edges/check_edges.py", "api/edges/document_edge.py", "api/edges/document_edges.py", "api/edges/edge_check_report.py", "api/edges/edge_effects.py", "api/edges/edge_evidence.py", "api/edges/edge_reading.py", "api/edges/edge_serialization.py", "api/edges/init_relations.py", "api/edges/rebuild_edges.py", "api/edges/referrer.py", "api/edges/referrer_frontmatter.py", "api/edges/referrers.py", "api/edges/relation_models.py", "api/edges/relations_init_report.py", "api/edges/rewrite_mentions.py", "api/edges/rewrite_plan.py", "api/edges/rewrite_references.py", "api/edges/rewrite_report.py", "api/edges/rewrite_values.py", "api/edges/unresolved_references.py", "api/edges/project_graph", "api/graph", "store/edge_sync.py", "store/edge_rebuild.py", "store/edge_doc_contribution.py", "store/model_node.py"]
external = []
does = "leer, reconstruir y verificar el índice de aristas; ejecutar consultas de grafo"
identity = false

[[axis]]
id = "puertos"
ring = "0a"
paths = ["ports"]
external = []
does = "hablar con lo que no es sldb: hoy, correr git; una función por pregunta que sldb le hace"
identity = false
note = "no importa nada de sldb; `tools/check_axes.py --ports` exige que ninguna otra pieza lance git"

[[axis]]
id = "codigo"
ring = "0a"
paths = ["code"]
external = ["ast", "tree-sitter", "tree-sitter-python"]
does = "leer código Python como símbolos con tree-sitter, y un fingerprint por nodo de cada definición (portado de kimun)"
identity = false
note = "no importa nada de sldb: es la superficie de entrada del código, como `core/ast` lo es del Markdown"

[[axis]]
id = "anclaje"
ring = "1"
paths = ["api/anchors", "api/code"]
external = []
does = "anclar una afirmación a un símbolo de código: grabar lo visto, comprobarlo, reconectar lo que se movió; y exponer los facts de código con su span y source_hash"
identity = false

[[axis]]
id = "cache"
ring = "0b"
paths = ["store/built_cache.py", "store/disk_caches.py", "store/runtime_cache.py", "store/runtime_cache_disk.py", "store/runtime_cache_signature.py", "store/user_cache.py", "store/derived_rebuild.py"]
external = []
does = "memorizar lo derivado y saber cuándo invalidarlo"
identity = false

[[axis]]
id = "codec"
ring = "0b"
paths = ["store/codec.py", "store/runtime_codec.py", "store/model_contract.py"]
external = []
does = "serializar y deserializar el estado del almacén, y leer lo que una clase de modelo declara: las costuras del almacén hacia el resto de sldb"
identity = false

[[axis]]
id = "migracion"
ring = "2"
paths = ["store/migration.py", "store/migration_hash_names.py", "store/migration_legacy_layout.py", "store/legacy_contract.py"]
external = []
does = "leer almacenes escritos por versiones anteriores"
identity = false
note = "aquí viven las decisiones que los diagnosticadores encontraron solo en comentarios"

[[axis]]
id = "federacion"
ring = "2"
paths = ["store/catalog.py", "store/link_path.py", "store/facade.py"]
external = []
does = "encontrar almacenes, resolver entre varios y ofrecer la fachada de consulta"
identity = false

[[axis]]
id = "errores"
ring = "0a"
paths = ["core/exceptions", "store/exceptions.py", "core/finding.py", "core/finding_route.py"]
external = []
does = "la jerarquía de excepciones del sistema, y el hallazgo (error o alerta) que reporta un comando"
identity = false
note = "la capa más baja que todas las demás necesitan nombrar; por eso R2 importaba"

[[axis]]
id = "lectura_de_fuentes"
ring = "0a"
paths = ["store/source_read.py", "store/source_guard.py"]
external = []
does = "decidir si un documento trackeado se puede leer (dentro de la raíz, sin symlinks) y leerlo sin seguir symlinks"
identity = false
note = """
Separado de `identidad_y_hash` en la tarea de seguridad live_stale (inbox 9c9dac6b, 2026-11-11):
calcular una huella y decidir si un archivo se puede abrir son dos trabajos, y
`tests/test_clean_code_rules.py` limita el tamaño de `store/hashing.py`. Mismo nivel que
`identidad_y_hash` (unidad `nucleo`): no importa nada del almacén.
"""

[[axis]]
id = "identidad_y_hash"
ring = "0b"
paths = ["store/hashing.py", "store/documents_hash.py"]
external = []
does = "calcular y comparar las huellas que detectan deriva"
identity = true
note = """
De identidad porque es lo que hace que un documento derivado sea verificable
contra su origen. Sin esto el sistema produce documentación; con esto produce
proyecciones con detección de rancidez.
"""

[[axis_debt]]
id = "adaptador-sin-uso"
between = ["adaptadores"]
what = """
`selfdoc/click_scanner.py` está escrito completo y no se referencia desde `src/`
ni desde `tests/`. Ningún documento del almacén viene de él.

Y hay algo peor, verificado: **importa `click` en la línea 8, sin `try`, y `click`
no está en las dependencias del proyecto.**

No falla porque nadie lo carga: `sldb.selfdoc` se importa sin traer `click`, y
`click` está en el entorno local por dependencias ajenas (typer, langgraph-cli).
En un entorno limpio, cualquiera que importara este módulo obtendría
`ModuleNotFoundError`.

Es un fallo latente que solo existe porque el código está muerto. La prueba de
que no se ejercita es que el defecto sobrevivió.
"""
repair = """
Dos opciones honestas: declarar `click` como dependencia opcional y ejercitar el
adaptador con un caso real, o retirarlo. Lo que no sirve es dejarlo: parece una
capacidad y es un error de importación esperando.
"""

[[axis_debt]]
id = "superficie-autorada-unica"
between = ["superficie"]
what = """
`MarkdownASTHandler` es la única implementación concreta de `BaseASTHandler` tras
317 commits. La abstracción está ejercitada por tres adaptadores derivados y por
ninguna segunda superficie autorada.
"""
repair = """
Una segunda superficie autorada — o la declaración de que la abstracción es para
superficies derivadas y Markdown es la única autorada por diseño.
"""

# ---------------------------------------------------------------------------
# Unidades viables
#
# Los niveles de arriba son orden de dependencia. Esto es otra cosa: qué partes
# se pueden sostener por separado.
#
# La diferencia importa porque es el error natural al leer el grafo: los seis
# niveles del DAG NO son las unidades. Una unidad viable absorbe su propia
# variedad —cuando algo cambia dentro, se repara dentro— y un nivel no tiene por
# qué.
#
# La prueba: ¿tiene esta pieza sus propias siete funciones? El razonamiento
# completo en propuesta/06-NIVELES-NO-SON-UNIDADES.md.
# ---------------------------------------------------------------------------

[[axis]]
id = "vocabulario_visual"
ring = "3"
paths = ["notations", "models/notation", "models/notation_models.py"]
external = ["pydantic", "pyyaml"]
does = "notaciones, glifos, enlaces, paletas y vistas como modelos y catálogos builtin; absorbido de spec2viz (SV01)"
identity = false
note = """
Capa 0 a propósito: es vocabulario, no operación. La comprobación de que un `where`
parsea es un PUERTO (`where_check.connect_where_check`) que `api/notations` conecta al
parser del almacén; sin él no se comprueba, igual que cuando vivía fuera de sldb.
"""

[[axis]]
id = "vistas"
ring = "3"
paths = ["api/notations"]
external = []
does = "resolver una notación sobre documentos del almacén y evaluar vistas de proyección; sincronizar notaciones, paletas y specs de diagrama con su catálogo (SV02, D1)"
identity = false

[[axis]]
id = "reglas"
ring = "1"
paths = ["api/rules", "api/tags", "api/edges/edges_holding.py", "api/edges/edges_blocked.py"]
external = []
does = "evaluar RuleDoc con el lenguaje de predicados en escritura, transición y check, incremental y a punto fijo; los espacios de etiquetas como familia de reglas (GO06, GO08, GD27)"
identity = false
note = """
`api/tags` va acá y no en `semantica`: un espacio de etiquetas se verifica como una familia de
reglas (`builtin_tag_rules.py`, docs/architecture/tags.md), y `tag_check` es `rules check`
filtrado a esa familia. Clasificado en main-de-sldb-en-verde (2026-11-10), decisión revisable
del coordinador; alternativas descartadas en runs/subagents/sldb-ci-worker-report.md.
"""

[[axis]]
id = "vistas_compuestas"
ring = "3"
paths = ["api/views"]
external = []
does = "evaluar un ViewDoc con sections sobre un almacén, y el catálogo de vistas (GD25)"
identity = false
note = """
No va en `vistas` (unidad `notacion`): consume grafo, índice de aristas y persistencia, y
sumarlo a `notacion` la llevaba de necesitar 4 a 12, una consumidora neta como `operacion`.
Clasificado en main-de-sldb-en-verde (2026-11-10), decisión revisable del coordinador.
"""

[[unit]]
id = "nucleo"
axes = ["superficie", "representacion", "render", "contrato", "runtime", "identidad_y_hash", "lectura_de_fuentes", "errores", "codigo"]
needs = 4  # medido 2026-11-27 (refactor por anillos): models ya no reexporta los modelos de notación (corte contrato → vocabulario_visual); antes 5. medido 2026-11-10 (main-de-sldb-en-verde): GO06 suma contrato → grafo (models/rule_doc.py:62); antes 4/39
needed_by = 59  # medido 2026-11-17 (scan de enlaces): enlaces pide el analizador de superficie para no leer el código (links/scan_text.py → core/ast); antes 58. medido 2026-11-15 (D4): el emparejamiento de átomos avisa con findings (core/finding.py, api/matching/matching_findings.py); antes 57. medido 2026-11-15 (D1): la sincronizacion de specs suma vistas → contrato (models/relation_doc.py, api/notations/spec_refs.py); antes 56. medido 2026-11-15 (D2): vistas lee código Python por codigo (sldb.code.scan_tree, api/notations/component_spec_python.py) y avisa con errores (core/finding.py); antes 54. medido 2026-11-11 (secrest2): enlaces, adaptadores (selfdoc), op_aristas y op_modelos leen y escriben por la guarda lectura_de_fuentes (store/source_guard.py); antes 50. medido 2026-11-11 (secrest, rebasada sobre H9): las lecturas guardadas de consulta, secciones, semántica y aristas suman aristas hacia lectura_de_fuentes; antes 47. 2026-11-11 (H9): vistas_compuestas lee la ViewDoc enlazada por lectura_de_fuentes (api/views/view_source.py); antes 46. 2026-11-11 (seguridad live_stale): eje nuevo lectura_de_fuentes en nucleo; antes 43. 2026-11-10: GD26 op_almacen → runtime, y los ejes reglas y vistas_compuestas (→ contrato, errores, runtime); antes 4/39
indivisible = false
why = """
Los cinco ejes de identidad forman un nudo de 11 aristas internas. Lo declaré
indivisible y es falso: el corte mínimo son 4 aristas de peso total 6, calculado
por fuerza bruta sobre las 11.

Primero afirmé que bastaba mover `runtime/validation.py`. Lo simulé y el nudo
seguía: mover un archivo cambia de sitio el problema sin resolverlo.
"""
```

<!-- gone -->
```toml
[[unit]]
id = "persistencia"
axes = ["persistencia", "consulta", "federacion", "cache", "codec", "migracion", "bitacora", "semantica", "indice_de_aristas"]
needs = 24  # medido 2026-11-27 (refactor por anillos): doc_hashes sale de api/journal.py a api/documents/doc_hashes.py (corte bitácora → op_almacen); antes 25. medido 2026-11-19 (H11b): consulta lee la caché de filas de documentos por cache_keys del índice de aristas (store/query_engine/document_rows_disk.py); antes 24. medido 2026-11-11 (secrest): lecturas de documentos trackeados por la guarda lectura_de_fuentes; antes 22. 2026-11-11 (seguridad live_stale): aristas nuevas hacia el eje lectura_de_fuentes; antes 21. 2026-11-10 (main-de-sldb-en-verde): GO05 api/where.py → op_aristas, GD23 query_engine/document_selection.py → op_modelos; antes 19/36
needed_by = 48  # medido 2026-11-27 (refactor por anillos): store/predicates.py pasa de federación a persistencia y store/query.py de federación a consulta (reclasificaciones); doc_hashes sale de api/journal.py; antes 51. medido 2026-11-25 (anchors_resolve): api/anchors/resolve_pointers.py lee el DAG semántico y los documentos por store/; antes 50. medido 2026-11-21 (dirty persistido): op_documentos persiste el conjunto sucio por store/documents_dirty_persist.py (lock, layout, firma); antes 49. medido 2026-11-15 (D1): find_store de la sincronizacion de specs reutiliza store/resolver.py (vistas → federacion, api/notations/spec_refs.py); antes 48. medido 2026-11-15 (sldb mcp): el eje mcp lee por store/layout.py (cache_dir del log de señales); antes 47. medido 2026-11-10: GO07, GD23, GD24 (op_documentos y anclaje → codec, consulta, indice_de_aristas) y los ejes reglas y vistas_compuestas; antes 19/36
why = "el centro de gravedad del sistema: 110 aristas entran desde los ejes de operación"

[[unit]]
id = "puertos"
axes = ["puertos"]
needs = 0
needed_by = 2  # medido 2026-11-28 (refactor por módulos): op_almacen y op_documentos llaman a git por ports/git.py
extractable_today = false
why = "la interfaz con git: no depende de nadie y la llaman desde el almacén y las operaciones"

[[unit]]
id = "grafo"
axes = ["grafo"]
needs = 5  # GO03: eval de store/graph/backend reutiliza el parser where de store/query_engine
needed_by = 9  # medido 2026-11-19 (H11b): semantica carga networkx por el import perezoso del grafo (store/semantic_dag_graph.py → graph/analysis/lazy_networkx.py); antes 8. medido 2026-11-10 (main-de-sldb-en-verde): GO06 contrato (models/rule_doc.py:62), GD25 vocabulario_visual (models/notation/view_doc_checks.py:61), reglas y vistas_compuestas; antes 4 (GO05)
extractable_today = false
why = """
Unidad propia: 33 archivos, 28 de ellos autónomos. Necesita 7 imports de cuatro
ejes y lo necesitan 20 —casi todos de `op_aristas`—, así que produce mucho más de
lo que consume.

No extraíble hoy por la deuda `axis_boundary_debt`: cinco archivos convierten
entre el formato del índice de aristas y el del motor. Cortar esa conversión
—moviéndola al índice, que ya depende del motor— lo deja sin dependencias.
"""

[[unit]]
id = "adaptadores"
axes = ["adaptadores"]
needs = 6  # medido 2026-11-11 (secrest2): selfdoc rechaza un symlink en knowledge/ por la guarda lectura_de_fuentes; antes 5.
needed_by = 0
extractable_today = true
why = "nadie depende de él; deriva documentos de Python, argparse y click"
```

<!-- gone -->
```toml
[[unit]]
id = "mcp"
axes = ["mcp"]
needs = 3  # medido 2026-11-15 (sldb mcp): persistencia, recuperacion y operacion
needed_by = 0
extractable_today = false
why = "transporte: nadie depende de él salvo la interfaz (`sldb mcp`, import diferido); lee y escribe solo por sldb.api"

[[unit]]
id = "recuperacion"
axes = ["recuperacion"]
needs = 8  # medido 2026-11-27 (refactor por anillos): corpus lee doc_hashes de api/documents y no de api/journal.py; antes 9. medido (D4): el emparejamiento de átomos con elementos de diagrama (api/matching/explicit_*, store_*, spec_view_elements) lee documentos y aristas por sldb.api, colecciones de specs de api/notations y avisa con findings; antes 4
needed_by = 1  # medido 2026-11-15 (sldb mcp): las sugerencias de señales usan api.matching; antes 0
extractable_today = true
why = "solo el eje mcp depende de él; puerto Embedder sin dependencia vectorial propia"

# No son unidades, y conviene decir por qué:

[[unit]]
id = "notacion"
axes = ["vocabulario_visual", "vistas"]
needs = 8  # medido 2026-11-15 (D1): la sincronizacion de specs suma vistas → contrato (models/relation_doc.py) y vistas → federacion (store/resolver.py), en api/notations/spec_refs.py; antes 6. medido 2026-11-15 (D2): el spec de componentes desde Python suma vistas → codigo y vistas → errores (api/notations/component_spec_python.py, component_spec_findings.py); antes 4. medido 2026-11-10 (main-de-sldb-en-verde): GD25 suma vocabulario_visual → grafo (models/notation/view_doc_checks.py:61); antes 3
needed_by = 3  # medido 2026-11-27 (refactor por anillos): models ya no reexporta los modelos de notación (corte contrato → vocabulario_visual); antes 4. medido (D4): api/matching/spec_view_elements.py reutiliza las colecciones de elementos de api/notations; antes 3. medido 2026-11-10: GD25 vistas_compuestas → vocabulario_visual; antes 2
indivisible = false
why = """
Lo que spec2viz hacía fuera del repositorio, adentro: el vocabulario (capa 0) y
el resolvedor (capa 3) son una capacidad con una superficie propia (`sldb
notations`, `/notations/*`, `/views/projection*`). Las cuentas las dice la puerta.
"""

[[non_unit]]
id = "operacion"
axes = ["op_almacen", "op_documentos", "op_modelos", "op_aristas", "anclaje", "reglas", "vistas_compuestas"]
needs = 74  # medido 2026-11-28 (refactor por módulos): op_almacen y op_documentos hablan con git por el eje puertos (ports/git.py); antes 72. medido 2026-11-27 (refactor por anillos): store/query.py pasa de federación a consulta (reclasificación); antes 73. medido 2026-11-25 (anchors_resolve): api/anchors/resolve_pointers.py → persistencia; antes 72. medido 2026-11-21 (dirty persistido): op_documentos persiste el conjunto sucio por store/documents_dirty_persist.py (lock, layout, firma); antes 71. medido 2026-11-11 (secrest2): op_aristas, op_modelos y op_documentos leen y escriben por store/source_guard.py; antes 70. medido 2026-11-11 (secrest, rebasada sobre H9): api/stores y api/documents leen por la guarda lectura_de_fuentes; antes 69. 2026-11-11 (H9): vistas_compuestas → lectura_de_fuentes (api/views/view_source.py); antes 68. 2026-11-11 (seguridad live_stale): aristas nuevas hacia el eje lectura_de_fuentes; antes 66. 2026-11-10 (main-de-sldb-en-verde): 13 aristas de los ejes reglas y vistas_compuestas, y GO07, GD23, GD24, GD26; antes 47/9
needed_by = 14  # medido 2026-11-27 (refactor por anillos): corpus lee doc_hashes de api/documents y no de api/journal.py; antes 15. medido (D4): api/matching lee por api/documents (runtime_documents), api/stores (open_store) y api/edges (edge_reading); antes 12. medido 2026-11-15 (sldb mcp): el eje mcp es transporte sobre api; antes 11. medido 2026-11-10: GO05 api/where.py → op_aristas, GD23 → op_modelos; antes 47/9
verdict = "fachada"
why = """
158 archivos, el grupo más grande, y el candidato más obvio por tamaño. Pero
necesita 16 ejes de fuera y solo 6 lo necesitan: es un consumidor neto.

Compone operaciones sobre lo que otras unidades producen y no produce nada que
otras necesiten. Eso es legítimo —es transporte— pero no absorbe su propia
variedad: cualquier cambio en las unidades de abajo la obliga a cambiar.
"""

[[non_unit]]
id = "enlaces"
axes = ["enlaces"]
needs = 4  # medido 2026-11-27 (refactor por anillos): store/predicates.py pasa de federación a persistencia (reclasificación); antes 5. medido 2026-11-17 (scan de enlaces): el scan parsea con el markdown-it de superficie (links/scan_text.py → core/ast/markdown_ast_handler.py) y salta el código; antes 4. medido 2026-11-11 (secrest2): el resolver de enlaces chequea la guarda lectura_de_fuentes antes de resolver, y nombra el objetivo único con errores; antes 2.
needed_by = 0
verdict = "capacidad sin superficie"
why = """
7 archivos que parsean, resuelven y recuperan referencias entre documentos, y
componen un documento a partir de otros. Solo los usa la interfaz.

Lo descarté primero por tamaño y era mal criterio: `compose_document` es una
capacidad real que está construida y no expuesta. No es una sobra, es una
superficie que falta.
"""
```
