# Fichas de capacidades

Paso 3 (primera mitad) de `../metodologia.md`: lo que el sistema sabe hacer hoy, leído desde el código. No juzga lo que debería ser ni propone principios. Rutas relativas a `/home/jp/proyectos/SLDB_1/sldb` salvo que se diga otra cosa. Fecha de la lectura: 2026-11-27.

## Cómo leer las fichas

- **Verificado** = lo leí en el archivo citado o lo ejecuté (`--help`, `tools/check_axes.py --map|--units|--dag`). **Inferido** = lo deduje de nombres o de conteos; va marcado. **duda del extractor** = no pude cerrarlo.
- **Uso** cuenta archivos de `src/sldb` (excluido el propio y los `__init__.py`) en que aparece el nombre del símbolo principal como palabra, más archivos de `tests/`. Es una aproximación por nombre, no un grafo de importaciones: un nombre genérico (`init_store`, `candidates`, `inbox`) infla el número y un reexport lo oculta. Para los repos hermanos usé además las líneas `from sldb… import` reales de `deskops/` y `IR/` (grep, solo lectura). `UIs/graph_ui` no importa Python de sldb salvo un adaptador (`UIs/graph_ui/src/adapters/snapshot_adapter.py:7` importa `sldb.api.graph.GraphSnapshot`); consume sldb por HTTP (`sldb serve`) y por la CLI (verificado por grep de rutas en sus fuentes `.js`; aproximado).
- Los 32 ejes de `contracts/layers.toml` son los declarados; los ids de eje de cada ficha salen de ahí. Las líneas de `layers.toml` citadas son las del archivo.
- Sobre `Aplica a`: el repo declara en `contracts/identity.toml` que el núcleo "no distingue" entre superficie autorada (Markdown) y derivada (código). Lo comprobé: ni `code/`, ni `selfdoc/`, ni `api/code/`, ni `api/anchors/` importan `sldb.core.ast` ni `sldb.core.ir` (grep, sin resultados). `MeaningNode`/`SurfaceNode` solo los construye `api/records/build_ir.py` (a partir de Markdown). El código entra al almacén como lista plana de hechos (`code/facts.py`) o como documentos de modelos con plantilla Markdown (`models/python_symbol_doc.py:9`), no como el árbol de `core/ir`. La indistinción existe en el almacén (todo es documento), no en el árbol. Va como hallazgo en la sección 2.

Resumen cuantitativo del mapa (de `check_axes.py --map`): 32 ejes; el DAG de ejes tiene un nudo de 23 ejes (788 archivos) y no es DAG (`es DAG: NO`); unidades viables: nucleo, persistencia, grafo, adaptadores, mcp, recuperacion, notacion; `operacion` (370 archivos) es "fachada" y `enlaces` "capacidad sin superficie" (`contracts/layers.toml:710-720`).

## Capacidades

### A. Superficie, representación y contrato (núcleo)

#### CAP-001 — Markdown a árbol de bloques
- **Capacidad**: convierte texto Markdown (con frontmatter) en nodos `SLDBNode` de bloque alto nivel usando markdown-it-py; es la única implementación concreta de `BaseASTHandler`.
- **Eje**: `superficie`.
- **Dónde**: `src/sldb/core/ast/markdown_ast_handler.py:7` (`MarkdownASTHandler`), `src/sldb/core/ast/base_ast_handler.py:5`, `src/sldb/core/handlers/` (handlers de lista, tabla, texto, yaml).
- **Por dónde se llega**: indirecto, por `sldb extract|validate|docs *|sections *|ast show`; HTTP `/ast`, `/sections`, `/extract`.
- **Aplica a**: Markdown (verificado: `markdown_it` solo se importa en `core/ast/markdown_ast_handler.py` y `store/section_rebuild.py`).
- **Ejercida por tests**: sí, `tests/test_marker_invariants.py` (usa `AST_Handler`).
- **Razón escrita**: `contracts/layers.toml:210` ("texto a árbol unificado; la puerta de entrada de cualquier superficie"); `contracts/layers.toml:517-531` declara como deuda que no hay segunda superficie autorada.
- **Uso**: 2 módulos de `src` fuera del paquete por nombre exacto (la clase se usa vía `AST_Handler` alias; inferido); deskops importa `sldb.core.ast.AST_Handler` (1 vez); IR no; graph_ui no.

#### CAP-002 — Representación de significado y superficie (DocumentIR)
- **Capacidad**: proyecta un documento rastreado a `DocumentIR`: contexto, nodos de significado (`MeaningNode`), nodos de superficie (`SurfaceNode`) con `SourceSpan`, vista de grafo y contexto de sección.
- **Eje**: `representacion`.
- **Dónde**: `src/sldb/core/ir/document_ir.py:8`, `core/ir/meaning_node.py:5`, `core/ir/surface_node.py:5`, `src/sldb/api/records/build_ir.py:9` (`build_document_ir`), `src/sldb/api/documents/document_ast.py:32` (`build_ir_json`).
- **Por dónde se llega**: HTTP `/document/ir`; `sldb ast show` (inferido: construye AST del store, no IR; duda del extractor). Sin comando propio de IR.
- **Aplica a**: Markdown (solo `api/records` los construye; verificado por grep de `MeaningNode`).
- **Ejercida por tests**: solo indirecta, `tests/test_serve.py` (ruta `/document/ir`). Ningún test llama `DocumentIR` directo (el propio `layers.toml:752-757` lo dice: "`tests/core/` no existe").
- **Razón escrita**: `contracts/layers.toml:219` ("es *la* idea del sistema; sin esto lo que queda es un conversor de formato").
- **Uso**: 5 módulos de `src`; graph_ui consume `/document/ir` por HTTP (3 archivos con `build_document_ir`/ruta, aproximado); deskops e IR no.

#### CAP-003 — Segmentos editables con rangos exactos
- **Capacidad**: parte el texto renderizado de un documento en tramos editables y huecos literales con desplazamientos exactos, sin reanalizar el Markdown; soporta transclusión (documento, campo, diagrama).
- **Eje**: `superficie`, `render`, `op_documentos`.
- **Dónde**: `src/sldb/core/segments/segment_tree.py:16` (`build_segment_tree`), `core/segments/canonical_alignment.py:20`, `core/segments/instrumented_render.py:14`, `src/sldb/api/segments/build_document_segments.py:16`, `api/segments/build_extraction_segments.py:22`, `api/segments/extract_markdown_segments.py:20`.
- **Por dónde se llega**: HTTP `GET /document/segments`, `POST /extract/segments`, `/render`; sin CLI.
- **Aplica a**: Markdown.
- **Ejercida por tests**: sí, `tests/test_document_segments.py`, `tests/test_extraction_segments.py`, `tests/test_segment_structure.py`.
- **Razón escrita**: `docs/architecture/segments-and-transclusion.md` (resumen: "breaks rendered document text into editable spans and literal gaps without re-parsing markdown"); no es contrato.
- **Uso**: 3 módulos de `src` (`build_document_segments`); graph_ui por HTTP (aprox.); deskops/IR no.

#### CAP-004 — Extraer datos validados desde Markdown con una plantilla
- **Capacidad**: dado un modelo (`StructuredNLDoc` con `__template__` y marcadores) extrae un payload validado del texto, con cursor secuencial y reconocimiento de bloques.
- **Eje**: `render` (extractores), `runtime`, `contrato`.
- **Dónde**: `src/sldb/runtime/validation.py:79` (`extract_model_data`), `core/template_extractor.py:7`, `core/data_extractor.py:8`, `core/extractor/recipe_matcher.py:5`, `core/extractor/section_boundary.py:14`.
- **Por dónde se llega**: `sldb extract`, `sldb validate`; HTTP `/extract`, `/models/validate`; API interna `sldb.runtime`.
- **Aplica a**: Markdown.
- **Ejercida por tests**: sí, `tests/test_section_body_extraction.py`, `tests/test_campo_con_default.py`.
- **Razón escrita**: `contracts/layers.toml:241-247` (nota de `runtime`: `extract_model_data` "es la operación que convierte texto en un modelo validado, que es la mitad del contrato del sistema").
- **Uso**: 14 módulos de `src`, 19 tests; deskops importa `extract_model_data` (15 veces) y `validate_model_input_roundtrip`; IR no; graph_ui por `/extract`.

#### CAP-005 — Renderizar datos a Markdown, reversible
- **Capacidad**: genera Markdown desde un payload y la plantilla del modelo (Jinja2, tablas, listas, YAML), registrando spans; round-trip con la extracción.
- **Eje**: `render`.
- **Dónde**: `src/sldb/core/renderer.py:15` (`SLDBRenderer`), `core/renderer_engine/`, `src/sldb/api/documents/document_render.py:19` (`render_document_markdown`).
- **Por dónde se llega**: `sldb render`; HTTP `/render`; indirecto por `docs create|update`.
- **Aplica a**: Markdown.
- **Ejercida por tests**: sí, `tests/test_standalone.py`.
- **Razón escrita**: `contracts/layers.toml:225` ("árbol a texto reversible; sin esto la representación es un volcado, no un lugar donde trabajar").
- **Uso**: 4 módulos de `src` por `SLDBRenderer`; deskops importa `render_model_markdown` (5 veces) y `TemplateExtractor`; IR/graph_ui no directo.

#### CAP-006 — Contrato de documento válido (StructuredNLDoc y familia de modelos)
- **Capacidad**: define qué es un documento válido: modelo pydantic con plantilla, semántica, familia, referencias, contención, composiciones, contrato (`__contract__`) y anclas de documento; incluye modelos builtin (RuleDoc, RelationDoc, ViewDoc, AnchorDoc, CodeAnchorDoc, ProvenanceBlock, PythonSymbolDoc, CliCommandDoc, KnowledgeSurface…).
- **Eje**: `contrato`.
- **Dónde**: `src/sldb/models/structured_doc.py:9`, `models/rule_doc.py`, `models/relation_doc.py`, `models/code_anchor_doc.py`, `models/python_symbol_doc.py:9`, `models/provenance_block.py`.
- **Por dónde se llega**: API pública `sldb.StructuredNLDoc`; `sldb models *`; HTTP `/models*`.
- **Aplica a**: ambos (hay modelos para Markdown autorado y para símbolos derivados de código; verificado en `models/`).
- **Ejercida por tests**: sí, 104 archivos de test nombran `StructuredNLDoc` (p. ej. `tests/test_campo_con_default.py`).
- **Razón escrita**: `contracts/layers.toml:232` ("qué es un documento válido").
- **Uso**: 54 módulos de `src`; deskops 14 archivos, IR 3, graph_ui 4 (por nombre).

#### CAP-007 — Política de evaluación de expresiones en plantillas
- **Capacidad**: configuración global (`safe`/`unsafe`, filtro de expresiones Python) que decide si una expresión de plantilla puede evaluarse.
- **Eje**: `runtime`.
- **Dónde**: `src/sldb/runtime/config.py:9` (`SLDBConfig`), `:58` (`python_expression_is_allowed`); env `SLDB_PYTHON_EXECUTION_MODE`.
- **Por dónde se llega**: API pública `sldb.configure/get_config/reset_config` (`src/sldb/__init__.py:6`); variable de entorno. Sin CLI.
- **Aplica a**: Markdown (plantillas Jinja del renderizador).
- **Ejercida por tests**: solo indirecta (`tests/conftest.py` y `tests/test_standalone.py` nombran `get_config`/`configure`); no hay test que ejerza `python_expression_is_allowed` por nombre.
- **Razón escrita**: `contracts/layers.toml:241-247`.
- **Uso**: `python_expression_is_allowed` lo usa 1 módulo (`core/renderer_engine/python_expr.py`); resto del paquete por `get_config`; hermanos: no.

#### CAP-008 — Composición y transclusión entre documentos
- **Capacidad**: expande transclusiones `![[…]]` (documento, sección, campo) en un Markdown compuesto, con resolución relativa a una raíz.
- **Eje**: `enlaces`, `op_documentos`.
- **Dónde**: `src/sldb/links/composer.py:24` (`compose_document`), `links/sections.py:30`, `api/segments/composition_spec.py:10`, `api/segments/field_ref_resolver.py:14`.
- **Por dónde se llega**: `sldb docs compose`, `sldb legacy compose`, `sldb render --ref-root`.
- **Aplica a**: Markdown.
- **Ejercida por tests**: sí, `tests/test_composition.py`, `tests/test_composition_sections.py`.
- **Razón escrita**: `contracts/layers.toml:715-720` ("`compose_document` es una capacidad real que está construida y no expuesta"). Esa frase quedó vieja: hoy `docs compose` la expone (verificado por `python -m sldb docs --help`).
- **Uso**: 5 módulos de `src`; hermanos: no.

#### CAP-009 — Enlaces `[[…]]` entre documentos: parsear, resolver, recuperar, auditar
- **Capacidad**: parsea enlaces de wiki, los resuelve contra documentos rastreados (también de almacenes vinculados), informa destinos y audita rotos.
- **Eje**: `enlaces`.
- **Dónde**: `src/sldb/links/parser.py:18`, `links/resolver.py:50`, `links/recovery.py:24`, `links/audit.py:10`, `links/render.py:30`, `links/scan_text.py:64`.
- **Por dónde se llega**: `sldb docs recover`, `sldb legacy recover`; sin HTTP ni MCP propios.
- **Aplica a**: Markdown (`links/scan_text.py` pide al analizador de superficie saltar el código; `layers.toml:546-` nota de `unit` `nucleo`).
- **Ejercida por tests**: sí, `tests/test_links.py`; `audit_links` no la nombra ningún test (src=2, tests=0).
- **Razón escrita**: ninguna específica (la frase de `layers.toml:353` es solo `does`).
- **Uso**: 2-3 módulos de `src`; graph_ui 1 archivo (por nombre); deskops/IR no.

### B. Identidad, hash y lectura guardada

#### CAP-010 — Huellas por contenido, campo, contrato de modelo y capa
- **Capacidad**: calcula SHA-256 de un payload (JSON canónico), de cada campo, del contrato de un modelo, y compone el árbol de hashes (documento → modelo → almacén) para detectar deriva.
- **Eje**: `identidad_y_hash`, `persistencia`.
- **Dónde**: `src/sldb/store/hashing.py:14` (`hash_payload`), `:20`, `:41`, `:62`, `:80` (`hash_model_contract`), `:106` (`hash_model_layer`).
- **Por dónde se llega**: `sldb stores update|check|build`, `sldb models update`; solo API interna para el hash puro.
- **Aplica a**: indistinto (opera sobre payloads; verificado).
- **Ejercida por tests**: sí, `tests/store/test_hashing.py`, `tests/store/test_merkle_shards.py`, `tests/store/test_merkle_cost.py`.
- **Razón escrita**: `contracts/layers.toml:486-491` ("De identidad porque es lo que hace que un documento derivado sea verificable contra su origen. Sin esto el sistema produce documentación; con esto produce proyecciones con detección de rancidez.").
- **Uso**: 3 módulos de `src` por `hash_payload` (más reexports); deskops importa `hash_model_contract` y `hash_fields_with_map`; IR/graph_ui no.

#### CAP-011 — Hash por operación y roster de documentos (cascada Merkle incremental)
- **Capacidad**: mantiene el conjunto de documentos sucios y recalcula solo las capas afectadas (roster, nodo de modelo, `store_hash`); el sucio se persiste en la caché para el modo incremental.
- **Eje**: `identidad_y_hash`, `op_documentos`, `cache`.
- **Dónde**: `src/sldb/store/documents_hash.py:27` (`new_operation`), `:97`; `store/documents_dirty.py:24`; `store/documents_dirty_persist.py`.
- **Por dónde se llega**: indirecto (`stores update`, `docs update`); sin superficie propia.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/store/test_merkle_operation_cache.py`, `tests/store/test_documents_shards.py`.
- **Razón escrita**: ninguna (solo la medición en comentarios de `layers.toml:580-581` de `needed_by`).
- **Uso**: 5-9 módulos de `src`; hermanos no.

#### CAP-012 — Detección de deriva por conjunto de campos distinto
- **Capacidad**: decide si un documento fue firmado bajo otro conjunto de campos que el contrato actual (`absent is unknown`).
- **Eje**: `op_almacen`.
- **Dónde**: `src/sldb/store/field_set_drift.py:21` (`signed_under_other_fields`), `:38` (`document_drifted`).
- **Por dónde se llega**: indirecto, `stores check` (inferido por única referencia en `src`).
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/store/test_field_set_drift.py` (por nombre de archivo; no verifiqué el contenido).
- **Razón escrita**: `contracts/layers.toml:767-775` (la tolerancia "absent is unknown, never no-fields" aparece como ejemplo de regla de compatibilidad viviendo en comentarios).
- **Uso**: 1 módulo de `src`; hermanos no.

#### CAP-013 — Lectura de fuentes guardada (raíz, sin symlinks)
- **Capacidad**: decide si un documento rastreado puede leerse (dentro de la raíz del proyecto, sin symlinks) y lo lee o escribe sin seguir symlinks; cada lectura del sistema pasa por ahí.
- **Eje**: `lectura_de_fuentes`.
- **Dónde**: `src/sldb/store/source_read.py:24` (`unreadable_reason`), `:48` (`read_source_text`), `src/sldb/store/source_guard.py:45`, `:78` (`read_source_bytes`), `:66` (`write_source_text`).
- **Por dónde se llega**: solo API interna; efecto visible en `stores check` (alertas `live_stale`/ilegible).
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/store/test_tracked_reads_guarded.py`, `tests/store/test_live_stale_security.py`, `tests/security/` (13 archivos).
- **Razón escrita**: `contracts/layers.toml:473-479` (seguridad `live_stale`, inbox 9c9dac6b, 2026-11-11).
- **Uso**: `read_source_text` aparece en 21 módulos de `src`; hermanos no.

#### CAP-014 — Hallazgos (alert/error) con ruta de salida única
- **Capacidad**: unifica lo que un comando reporta como `Finding` (error o alerta) y lo enruta; la jerarquía de excepciones del sistema.
- **Eje**: `errores`.
- **Dónde**: `src/sldb/core/finding.py:18`, `core/finding_route.py:18`, `core/exceptions/`, `store/exceptions.py`.
- **Por dónde se llega**: toda la CLI (alertas con exit 0, errores con exit 1) y HTTP.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/store/test_alerts_never_silent.py`, `tests/api/test_policy.py`.
- **Razón escrita**: `contracts/layers.toml:465` ("la capa más baja que todas las demás necesitan nombrar; por eso R2 importaba").
- **Uso**: 40 módulos de `src`; deskops importa `SLDBError` y subclases (5 archivos); IR/graph_ui no.

### C. Almacén: ciclo de vida, índices, federación

#### CAP-015 — Crear un almacén `.sldb/` y sus índices de dos niveles
- **Capacidad**: inicializa un almacén (índice de almacén, índices de modelo, shards de documento, DAG semántico) y mantiene los índices derivados desde los shards.
- **Eje**: `persistencia`, `op_almacen`.
- **Dónde**: `src/sldb/api/stores/init_store.py:15`, `store/layout.py`, `store/io/store_index.py:29`, `store/io/shards.py`, `src/sldb/api/stores/update_store_indexes.py:17`.
- **Por dónde se llega**: `sldb stores init|update`, `sldb init`; HTTP `/stores`; MCP no.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/api/test_store_init_failures.py`, `tests/store/test_models_io.py`, `tests/store/test_update_fault_tolerance.py`.
- **Razón escrita**: `contracts/layers.toml:252` ("guardar, indexar, fragmentar, hashear").
- **Uso**: `init_store` (nombre genérico) 3 módulos de `src`, 94 tests por nombre; `update_store_indexes` 7 módulos; deskops importa `update_store_indexes` (3) y `load_store_index`, `load_models_index`; IR 1; graph_ui 4 archivos por `init`.

#### CAP-016 — Reconstruir el almacén desde su declaración (`store.yaml`)
- **Capacidad**: declara en `.sldb/store.yaml` modelos, includes, predicados y vínculos; reconstruye el almacén desde esa declaración y los Markdown; imprime la declaración que implica el índice; crea carpetas y semillas pendientes.
- **Eje**: `op_almacen`.
- **Dónde**: `src/sldb/api/stores/build_store.py:25`, `declare_store.py:22`, `scaffold_store.py:18`, `store_declaration.py:25`, `apply_declaration.py:29`, `include_resolution.py:21`.
- **Por dónde se llega**: `sldb stores build|declare|scaffold`.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/store/test_stores_build.py`, `tests/api/test_scaffold_store.py`, `tests/api/test_declare_store_authored.py`.
- **Razón escrita**: ninguna encontrada en contrato (verificado en `docs/architecture/store-declaration.md` solo por título, sin leerlo completo).
- **Uso**: `build_store` 9 módulos de `src`; deskops importa `StoreDeclaration`, `load_declaration`, `save_declaration`, `declared_files`, `apply_includes`, `declare_store` (varias); IR 1 (`Seed`/`scaffold`).

#### CAP-017 — Verificar la integridad del almacén y diagnosticarla
- **Capacidad**: recorre los índices y shards, compara hashes y reporta cada hallazgo por categoría (stale, huérfano, ilegible, contrato movido, ruido estructural, pérdida de reescritura…); `--apply` repara.
- **Eje**: `op_almacen`.
- **Dónde**: `src/sldb/api/stores/store_check.py:30` (`check_store`), `store/diagnostics.py:90` (`diagnose_store`), `api/stores/store_findings.py:28`, `api/stores/scan_rewrite_loss.py:13`, `api/stores/scan_structural_noise.py:18`.
- **Por dónde se llega**: `sldb stores check`; HTTP `/stores/check`; MCP `check_integrity`.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/store/test_diagnostics.py`, `tests/test_serve_stores_check.py`, `tests/mcp/test_read_tools.py`.
- **Razón escrita**: ninguna.
- **Uso**: `check_store` 7 módulos de `src`, `diagnose_store` 6; hermanos: graph_ui consulta `/stores/check` (2 archivos); deskops/IR no.

#### CAP-018 — Federación de almacenes: vincular, resolver entre varios, heredar modelos
- **Capacidad**: vincula almacenes por alias o ruta, resuelve documentos y modelos a través de ellos, hereda un modelo del almacén que lo posee, registra un catálogo de proyectos bajo HOME y reconcilia un catálogo contra un subárbol.
- **Eje**: `federacion`, `op_almacen`, `op_modelos`.
- **Dónde**: `src/sldb/api/stores/link_store.py:20`, `unlink_store.py:18`, `store/resolver.py:10`, `store/catalog.py:12`, `store/link_path.py`, `store/catalog_reconcile.py:11`, `api/model_registry/inherit_model.py:21`, `store/predicates.py:23`.
- **Por dónde se llega**: `sldb stores add|remove|list|reconcile`, `sldb models inherit`; HTTP `/stores`.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/test_linked_doc_refs.py`, `tests/api/test_unlink_store.py`, `tests/store/test_resolver.py`, `tests/store/test_catalog_reconcile.py`, `tests/api/test_inherit_model.py`.
- **Razón escrita**: `contracts/layers.toml:456` ("encontrar almacenes, resolver entre varios y ofrecer la fachada de consulta") y `docs/architecture/model-federation-on-the-graph.md` (no leído).
- **Uso**: `link_store` 5 módulos de `src`; deskops importa `link_store`, `store_links` (2); IR no; graph_ui no.

#### CAP-019 — Driver de merge git para `.sldb/` y reconstrucción de índices tras un merge
- **Capacidad**: instala el driver de merge que conserva los índices derivados y une las listas `include`; `rebuild-index` recalcula todos los hashes desde los shards y repara marcadores `<<<<<<<`.
- **Eje**: `op_almacen`.
- **Dónde**: `src/sldb/api/stores/merge_driver.py:31`, `merge_driver_install.py:15`, `ensure_merge_driver.py:17`, `rebuild_index.py:30`, `store_file_merge.py`, `merged_includes.py`.
- **Por dónde se llega**: `sldb stores merge-driver [--install]`, `sldb stores rebuild-index`.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/store/test_merge_driver_auto_install.py`, `tests/store/test_merkle_shards.py`.
- **Razón escrita**: `AGENTS.md` del repo (sección "Merge de .sldb"; contrato operativo, no principio).
- **Uso**: `merge_driver` 4 módulos de `src`; deskops importa `install_merge_driver` (1); IR no.

#### CAP-020 — Migrar almacenes de versiones anteriores
- **Capacidad**: lee almacenes de formato viejo (nombres `hash_a..hash_d`, layout de cache en `.sldb/runtime/`) y los migra; detecta la versión por existencia de archivos, no por un número.
- **Eje**: `migracion`.
- **Dónde**: `src/sldb/store/migration.py:72`, `store/migration_hash_names.py`, `store/migration_legacy_layout.py:37`, `src/sldb/api/stores/migrate_layout.py:31`, `migrate_hash_names.py:14`.
- **Por dónde se llega**: `sldb stores migrate-hashes`, `sldb stores migrate-layout`.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/store/test_migrate_layout.py`, `tests/api/test_migration_hash_names.py`, `tests/store/test_legacy_layout_migration.py`, `tests/store/test_upgrade_compat.py`.
- **Razón escrita**: `contracts/layers.toml:450` y `:767-805` (`persistencia_gap`: falta `layout_version`).
- **Uso**: 2-3 módulos de `src`; hermanos no.

#### CAP-021 — Cachés derivadas con invalidación
- **Capacidad**: memoriza lo derivado (documentos extraídos, filas, índices compuestos, vectores) en caché de proceso y de disco fuera de `.sldb/` (`.sldb_cache/`), con firma para invalidar.
- **Eje**: `cache`.
- **Dónde**: `src/sldb/store/runtime_cache.py:37` (`cached_store`), `store/built_cache.py:32`, `store/disk_caches.py`, `store/runtime_cache_disk.py`, `store/runtime_cache_signature.py`, `store/user_cache.py:35`, `store/derived_rebuild.py:13`.
- **Por dónde se llega**: solo API interna; `stores migrate-layout` mueve la caché.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/test_runtime_cache.py`, `tests/store/test_runtime_cache_outside_store.py`, `tests/store/test_cache_identity.py`, `tests/store/test_shard_cache_copies.py`.
- **Razón escrita**: `contracts/layers.toml:434` ("memorizar lo derivado y saber cuándo invalidarlo").
- **Uso**: `cached_store` 1 módulo de `src` fuera del paquete (`store/query.py`); hermanos no.

#### CAP-022 — Serializar el estado del almacén y leer el contrato de un modelo
- **Capacidad**: codec que serializa/deserializa documentos y estado del almacén, y lee lo que una clase de modelo declara (campos, referencias, contención, composiciones, indexados, anclas).
- **Eje**: `codec`.
- **Dónde**: `src/sldb/store/codec.py`, `store/runtime_codec.py`, `store/model_contract.py:90` (`contract_signature`).
- **Por dónde se llega**: solo API interna.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/store/test_store_seams.py`? (no abierto; inferido por el nombre; duda del extractor), `tests/store/test_contract_in_model_node.py`.
- **Razón escrita**: `contracts/layers.toml:441` ("las costuras del almacén hacia el resto de sldb").
- **Uso**: eje con 3 archivos; importado por `edge_index`, `grafo`, `semantica` (medido en `check_axes --map`: `indice_de_aristas → codec 10`).

#### CAP-023 — Exportar el estado semántico del almacén
- **Capacidad**: exporta un payload semántico (documentos, DAG, aristas) y lo convierte en snapshot de grafo.
- **Eje**: `op_almacen`, `op_aristas`.
- **Dónde**: `src/sldb/store/export.py:91` (`export_semantic_payload`), `:33` (`SemanticExporter`), `store/graph/ingest_sldb.py:27`.
- **Por dónde se llega**: `sldb stores semantic-export`, `sldb graph ingest-sldb`; HTTP `/semantic-export`.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/store/test_semantic_export.py`, `tests/store/test_export_contract_frozen.py`.
- **Razón escrita**: `docs/architecture/semantic-export-boundary.md` (no leído).
- **Uso**: 3 módulos de `src`; graph_ui consulta `/semantic-export` (4 archivos, por cadena); deskops no.

#### CAP-024 — Política de gitignore y cabecera del almacén
- **Capacidad**: calcula y escribe las líneas de `.gitignore` y la política del almacén (qué se versiona y qué es caché).
- **Eje**: `op_almacen`.
- **Dónde**: `src/sldb/api/stores/gitignore_policy.py:17`, `gitignore_lines.py`.
- **Por dónde se llega**: indirecto en `stores init|migrate-layout`.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/api/test_gitignore_policy.py`.
- **Razón escrita**: ninguna.
- **Uso**: 9 módulos de `src` por nombre (inflado); deskops 2, graph_ui 6 archivos (por nombre "gitignore"; no es uso de la función).

### D. Documentos: escritura, lotes, deshacer

#### CAP-025 — Crear, rastrear, desrastrear y borrar documentos
- **Capacidad**: crea un documento desde un modelo (renderiza y rastrea), rastrea un archivo existente, lo saca del almacén conservando el archivo, o lo borra con su archivo.
- **Eje**: `op_documentos`.
- **Dónde**: `src/sldb/api/documents/create_document.py:26`, `track_document_file.py:22`, `untrack_document.py:29`, `delete_document.py:12`.
- **Por dónde se llega**: `sldb docs create|track|untrack|delete`; HTTP `POST /docs/create|track|untrack`; MCP `apply_changes` (`CreateDocument`, `DeleteDocument`).
- **Aplica a**: Markdown autorado (modelos con plantilla) y documentos derivados de código (`PythonSymbolDoc` entra por `selfdoc python-sync`).
- **Ejercida por tests**: sí, `tests/api/test_api_documents.py`, `tests/api/test_api_creation.py`.
- **Razón escrita**: ninguna.
- **Uso**: `create_document` 12 módulos de `src`; deskops importa `track_document_file` (2), `untrack_document` (2); graph_ui 11 archivos por `create_document` (inflado).

#### CAP-026 — Actualizar documento y campos con validación y reescritura sin pérdida
- **Capacidad**: actualiza el contenido de un documento o un campo por ruta, valida contra el modelo, re-renderiza y rechaza reescrituras que pierden contenido o añaden ruido estructural.
- **Eje**: `op_documentos`.
- **Dónde**: `src/sldb/api/documents/payload_save.py:16` (`save_document_payload`), `payload_path_writing.py:48`, `lossy_overwrite.py:18`, `rewrite_loss.py:17`, `refuse_structural_noise.py:17`, `structural_noise.py:31`.
- **Por dónde se llega**: `sldb docs update`, `sldb fields create|update|remove|append|clean`; HTTP `POST /save`, `/fields`; MCP `apply_changes` (`UpdateDocument`).
- **Aplica a**: Markdown.
- **Ejercida por tests**: sí, `tests/api/test_lossy_overwrite_content.py`, `tests/api/test_rewrite_loss.py`, `tests/api/test_structural_noise.py`.
- **Razón escrita**: ninguna en contrato; el bug conocido `docs update` sin reglas figura en `metodologia.md` (paso 8).
- **Uso**: `save_document_payload` 14 módulos, 26 tests; deskops 1, IR 3, graph_ui 1 (por nombre).

#### CAP-027 — Reemplazar texto literal en documento rastreado o archivo plano
- **Capacidad**: reemplaza exactamente N ocurrencias de un literal en un documento rastreado (revalida y vuelve a rastrear) o en un archivo bajo la raíz.
- **Eje**: `op_documentos`.
- **Dónde**: `src/sldb/api/documents/replace_text.py:34`.
- **Por dónde se llega**: `sldb docs replace`.
- **Aplica a**: ambos (el archivo plano puede ser código; verificado en la ayuda: "or in a plain file under the project root").
- **Ejercida por tests**: sí, `tests/api/test_replace_text.py`, `tests/security/test_replace_text_race.py`.
- **Razón escrita**: ninguna.
- **Uso**: 3 módulos de `src`; deskops 3 archivos (por nombre).

#### CAP-028 — Mover archivos o directorios reescribiendo almacén y enlaces
- **Capacidad**: mueve (git mv) un archivo o directorio y arregla campos del almacén, enlaces Markdown y referencias que lo nombran; con `--dry-run`.
- **Eje**: `op_documentos`.
- **Dónde**: `src/sldb/api/documents/move_path.py:14`, `move_document.py:18`, `relocate_file.py:16`, `move_path_plan.py`, `move_path_links.py`.
- **Por dónde se llega**: `sldb move`.
- **Aplica a**: ambos (Markdown con enlaces y cualquier archivo; inferido de `move_path_files.py`).
- **Ejercida por tests**: sí, `tests/api/test_move_path.py`, `tests/cli/test_move_cli.py`.
- **Razón escrita**: ninguna.
- **Uso**: `move_path` 9 módulos de `src`; hermanos no.

#### CAP-029 — Lote atómico con prevalidación, simulación y deshacer
- **Capacidad**: aplica una lista de cambios en una transacción tras prevalidarla entera (forma, modelo registrado, ida y vuelta del payload, guardas, destino libre) y ejecutar reglas `on_write`; si algo falla no escribe; calcula el inverso para deshacer; `dry_run`.
- **Eje**: `op_documentos`, `bitacora`.
- **Dónde**: `src/sldb/api/documents/apply_batch.py:31`, `transaction.py:25`, `batch_prevalidate.py`, `batch_inverse.py:36`, `batch_simulation.py`, `undo_batches.py:18`.
- **Por dónde se llega**: HTTP `POST /save`; MCP `propose_changes`, `apply_changes`, `undo_changes`; API `sldb.api.transaction`, `apply_batch`.
- **Aplica a**: Markdown y documentos de cualquier modelo.
- **Ejercida por tests**: sí, `tests/api/test_apply_batch_dry_run.py`, `tests/api/test_transaction.py`, `tests/test_mcp_undo_across_sessions.py`.
- **Razón escrita**: `docs/architecture/transactions.md:7` ("it absorbs the `DocTransaction` deskops kept in its own `doc_io`").
- **Uso**: `transaction` 25 módulos de `src`; `apply_batch` 14; deskops importa `transaction`/`Transaction` (5 veces); IR 1 (por nombre).

#### CAP-030 — Bitácora de lotes para deshacer entre procesos
- **Capacidad**: guarda por lote el before-image y el hash posterior de cada documento, para deshacer en otra sesión.
- **Eje**: `bitacora`.
- **Dónde**: `src/sldb/store/write_journal.py:34` (`record`), `:43`, `:49`, `src/sldb/mcp/write/undo.py:16` (`UndoStack`).
- **Por dónde se llega**: MCP `undo_changes`; sin CLI.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/test_mcp_undo_across_sessions.py`.
- **Razón escrita**: `contracts/layers.toml:320` ("el registro de lotes aplicados … con que se deshace entre procesos; la cadena por hash retirada").
- **Uso**: `write_journal` 3 módulos de `src`; hermanos no.

#### CAP-031 — Historia del documento desde git
- **Capacidad**: lista las versiones comprometidas de un documento (quién firmó cada una y qué campos cambiaron) leyendo git sobre `.sldb/`.
- **Eje**: `op_documentos`.
- **Dónde**: `src/sldb/api/documents/document_history.py:23`, `document_history_versions.py`.
- **Por dónde se llega**: `sldb docs history`; `sldb journal` solo imprime el aviso de retiro.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/api/test_document_history.py`, `tests/store/test_text_history.py`.
- **Razón escrita**: `src/sldb/api/journal.py:1-6` ("The write journal, retired on 2026-11-04: the store's past is read from git."; `docs/architecture/journal-authority.md`).
- **Uso**: 1 módulo de `src`; hermanos no.

#### CAP-032 — Proveniencia firmada y actor
- **Capacidad**: sella cada documento escrito con un bloque `sldb` (autor, fecha, vía, hashes) y tiene el actor activo (`--actor`); el sello se excluye del hash de contenido.
- **Eje**: `op_documentos`, `contrato`.
- **Dónde**: `src/sldb/api/documents/provenance_stamp.py:37` (`stamped`), `api/actor.py:15`, `models/provenance_block.py`, `api/documents/content_hash.py` (`document_content_hash`).
- **Por dónde se llega**: indirecto en toda escritura; `--actor` global; `docs history`.
- **Aplica a**: Markdown (bloque en frontmatter) y documentos de modelos.
- **Ejercida por tests**: sí, `tests/api/test_provenance.py`, `tests/api/test_provenance_index.py`.
- **Razón escrita**: `docs/architecture/provenance.md` (no leído); `api/documents/content_hash.py:1-3` explica el hash: "Equal content hashes mean the same content however many times it was re-stamped".
- **Uso**: `stamped` 19 módulos de `src`; hermanos no.

#### CAP-033 — Política del almacén para escritura (reglas on_write, entrada)
- **Capacidad**: política configurable del almacén (qué respuesta por defecto ante un hallazgo) y compuerta `check_entering` que evalúa reglas al entrar un documento.
- **Eje**: `op_almacen`, `reglas`.
- **Dónde**: `src/sldb/api/stores/policy.py:22`, `src/sldb/api/documents/on_write_gate.py:15`.
- **Por dónde se llega**: indirecto, escritura por `docs *`, `/save`, MCP.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/api/test_policy.py`, `tests/api/test_on_write_entering.py`.
- **Razón escrita**: ninguna.
- **Uso**: `Policy` 6 módulos de `src`; IR 4 archivos por nombre `Policy` (inflado).

### E. Campos, secciones, selección y búsqueda

#### CAP-034 — Ver y consultar campos y secciones de documentos
- **Capacidad**: muestra el esquema de un campo o su valor, consulta un camino de campo en todos los documentos, y expone las secciones jerárquicas de un documento con sus campos.
- **Eje**: `op_documentos`, `op_modelos`.
- **Dónde**: `src/sldb/api/records/fields.py:12` (`query_field_records`), `api/records/section_record.py:5`, `store/section_rebuild.py:91` (`rebuild_sections_indexes`), `store/section_sync.py:24`, `api/schema/describe_field.py:11`.
- **Por dónde se llega**: `sldb fields show|query`, `sldb sections show|find|fields`; HTTP `/fields`, `/sections`.
- **Aplica a**: Markdown (las secciones salen de reanalizar con markdown-it; `contracts/layers.toml:379-383` lo marca como la única fuga de esa dependencia).
- **Ejercida por tests**: sí, `tests/test_cli_v2.py`, `tests/security/test_guard_sections_show.py`, `tests/store/test_section_rebuild.py`.
- **Razón escrita**: ninguna.
- **Uso**: `rebuild_sections_indexes` 8 módulos de `src`; hermanos no.

#### CAP-035 — Seleccionar documentos por conjunción de claves
- **Capacidad**: nombra qué documentos rastreados cumplen un selector (modelo, ref, prefijo, ruta, predicado `where`, etiquetas), con caché en disco de filas.
- **Eje**: `op_documentos`, `consulta`.
- **Dónde**: `src/sldb/api/documents/select_documents.py:23`, `selector.py:8`, `src/sldb/store/query_engine/document_selection.py:25`, `document_rows_disk.py`.
- **Por dónde se llega**: `sldb docs select`; HTTP `/docs/select`; MCP `select_documents`.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/api/test_select_documents.py`, `tests/api/test_select_documents_disk.py`.
- **Razón escrita**: `docs/architecture/selectors.md` (no leído).
- **Uso**: `select_documents` 20 módulos de `src`; deskops importa `select_documents` (3); IR 2.

#### CAP-036 — Búsqueda unificada semántica + física (`find`) y explorar docs/docstrings
- **Capacidad**: busca por término sobre tipos (store, model, doc, section, field) en modo semántico (etiquetas) o físico (nombres, rutas, títulos), regex, difuso, con proyección y `--where`; `explore` busca en docs del repo y docstrings sin pasar por el almacén.
- **Eje**: `consulta`.
- **Dónde**: `src/sldb/api/search.py:26`, `store/query_engine/` (`global_semantic.py`, `structural.py`, `semantic.py`), `cli/commands/find.py:8`, `cli/commands/explore.py:16`.
- **Por dónde se llega**: `sldb find`, `sldb explore`, `sldb sections find`; HTTP `/find`.
- **Aplica a**: indistinto en `find`; `explore` es texto plano + docstrings Python (inferido de `explore_docs.py`/`explore_code.py`).
- **Ejercida por tests**: sí, `tests/test_cli_v2.py`, `tests/store/test_example_queries.py`.
- **Razón escrita**: ninguna.
- **Uso**: `search(` 20 módulos de `src` por nombre (inflado); deskops importa `search` 8 archivos (por nombre); graph_ui consulta `/find`.

#### CAP-037 — Lenguaje de predicados (`--where`, reglas, vistas)
- **Capacidad**: parsea y evalúa un lenguaje de predicados (`has(f)`, igualdad, `and/or/not`, cuantificadores `any(...)`, caminos por aristas, conteo, etiquetas semánticas) sobre un payload o sobre el grafo, con explicación por cláusula.
- **Eje**: `consulta`, `grafo`, `reglas`.
- **Dónde**: `src/sldb/store/graph/language/predicate_parser.py:19`, `predicate_eval.py:14`, `predicate_explain.py`, `predicate_paths.py`, `src/sldb/api/where.py:23` (`where_matches`), `:40` (`where_findings`).
- **Por dónde se llega**: `sldb find --where [--explain]`, `docs select`, `rules check|explain`, `views`; HTTP `/find`; MCP `select_documents(where=…)`.
- **Aplica a**: indistinto (opera sobre payloads).
- **Ejercida por tests**: sí, `tests/store/test_predicate_language.py`, `tests/test_rules_language_spec.py`, `tests/store/test_where_retired.py` (los lenguajes viejos están retirados).
- **Razón escrita**: `tests/store/test_where_retired.py:1-3` ("GO10: the old query languages are gone from `src/` and `docs/`"); `docs/architecture/rules-language.md` (no leído).
- **Uso**: `parse_predicate` 11 módulos de `src`; deskops importa `contract_hash` (1); hermanos: graph_ui `where` 2 archivos (por nombre).

### F. Índice de aristas y grafo

#### CAP-038 — Índice de aristas derivadas de documentos, compuesto con almacenes vinculados
- **Capacidad**: deriva aristas tipadas de los documentos (referencias declaradas, contención, composición, menciones, anclas de documento, evidencia), las mantiene incrementalmente por shard, y compone el índice local con el de los vinculados.
- **Eje**: `indice_de_aristas`, `op_aristas`.
- **Dónde**: `src/sldb/store/edge_index/edge_index.py:15` (`EdgeIndex`), `compose.py:26`, `declared_references.py:38`, `doc_anchor_edges.py:19`, `src/sldb/store/edge_rebuild.py`, `edge_sync.py`, `src/sldb/api/edges/rebuild_edges.py:18`.
- **Por dónde se llega**: `sldb edges rebuild|show|unresolved`, `sldb graph *`; HTTP `/edges*`; MCP `neighbors`, `neighborhood`.
- **Aplica a**: indistinto (referencias declaradas en campos); las menciones en prosa dependen de Markdown.
- **Ejercida por tests**: sí, `tests/store/test_edges_follow_the_contract.py`, `tests/api/test_api_edges.py`, `tests/store/test_payload_projection.py`.
- **Razón escrita**: `contracts/layers.toml:302` ("contado junto al grafo en el primer mapa, y es un error: el motor no sabe de documentos").
- **Uso**: `EdgeIndex` 16 módulos de `src`; `rebuild_edges` 15; graph_ui por `rebuild_edges` 3 archivos (aprox.); hermanos: ninguna importación directa de `edge_index`.

#### CAP-039 — Verificar aristas contra su tipo de relación y rechazar ciclos
- **Capacidad**: valida cada arista contra su `RelationTypeDoc` (dominio, rango, cardinalidad) y reporta ciclos en relaciones que deben ser DAG.
- **Eje**: `op_aristas`, `indice_de_aristas`.
- **Dónde**: `src/sldb/api/edges/check_edges.py:16`, `store/edge_index/validation.py:28`, `store/edge_index/acyclic.py:17` (`cycle_errors`), `models/relation_type_doc.py`.
- **Por dónde se llega**: `sldb edges check`; MCP `propose_changes` (rechaza aristas inválidas); `sldb stores check`.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/test_mcp_propose_rejects_invalid_edges.py`, `tests/store/test_graph_analysis.py`.
- **Razón escrita**: ninguna.
- **Uso**: `check_edges` 9 módulos de `src`; hermanos no.

#### CAP-040 — Tipos de relación y relaciones declaradas (init, lectura)
- **Capacidad**: registra los tipos de relación builtin y los modelos `RelationDoc`/`RelationTypeDoc`; lee aristas y nodos del índice; declara aristas autoradas.
- **Eje**: `op_aristas`, `contrato`.
- **Dónde**: `src/sldb/api/edges/init_relations.py:15`, `edge_reading.py:14`, `builtin_relation_writes.py`, `models/builtin_relation_types.py`, `api/edges/document_edges.py:15`.
- **Por dónde se llega**: `sldb edges init|show`; HTTP `/edges`; MCP `list_relation_types`, `describe_relation_type`, `AssertEdge`/`RetractEdge`.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/test_serve_edges_docs.py`, `tests/test_relation_models.py`.
- **Razón escrita**: ninguna.
- **Uso**: `init_relations` 6 módulos de `src`; deskops importa `init_relations` (2), `RelationDoc`, `RelationTypeDoc`; IR 1; graph_ui 1.

#### CAP-041 — Quién referencia a qué, y reescribir referencias todo o nada
- **Capacidad**: lista todas las referencias a un documento o nodo de proyecto (campos declarados y menciones en prosa) y las reescribe o quita de forma atómica; informa referencias sin destino.
- **Eje**: `op_aristas`.
- **Dónde**: `src/sldb/api/edges/referrers.py:55`, `rewrite_references.py:30`, `unresolved_references.py:12`, `rewrite_mentions.py`, `rewrite_values.py`.
- **Por dónde se llega**: `sldb edges referrers|rewrite|unresolved`; HTTP `/edges/referrers`, `POST /edges/rewrite`.
- **Aplica a**: ambos (campos de cualquier documento; menciones en texto, y rutas de código si el grafo de proyecto las declara; inferido).
- **Ejercida por tests**: sí, `tests/api/test_referrers.py`, `tests/api/test_rewrite_references.py`, `tests/api/test_unresolved_references.py`.
- **Razón escrita**: ninguna.
- **Uso**: `referrers` 11 módulos de `src`; deskops importa `Target` (2) y usa `referrers` (6 archivos); graph_ui: sin evidencia en rutas JS buscadas (0 coincidencias).

#### CAP-042 — Evidencia de arista y estado vivo/rancio de lo que apunta
- **Capacidad**: sella en cada arista la evidencia (hash visto del destino) y calcula si el destino sigue igual (`live_stale`).
- **Eje**: `indice_de_aristas`, `op_aristas`.
- **Dónde**: `src/sldb/api/edges/edge_evidence.py:21` (`stamp_evidence`), `store/edge_index/live_stale.py:32`, `store/edge_index/edge_evidence.py`.
- **Por dónde se llega**: `sldb stores check`/`edges show` (inferido: las alertas `live_stale`).
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/store/test_edge_evidence.py`, `tests/store/test_live_stale_security.py`.
- **Razón escrita**: `docs/architecture/evidence-model-family.md` (no leído).
- **Uso**: `live_stale` 8 módulos de `src`; `stamp_evidence` 1; hermanos no.

#### CAP-043 — Analizar el grafo: camino, ciclos, orden, componentes, centralidad, similitud estructural
- **Capacidad**: sobre el índice de aristas calcula caminos (con explicación), ciclos, orden topológico y capas, componentes, aislados, centralidad y nodos similares por destinos compartidos, detrás de un puerto `GraphBackend` (networkx hoy).
- **Eje**: `grafo`, `op_aristas`.
- **Dónde**: `src/sldb/api/graph/analyze.py:25` (`graph_path`), `:40`, `:45`, `:55`, `:70`, `:75`; `store/graph/backend/networkx_backend.py:39`, `store/graph/backend/protocol.py:14`, `store/graph/analysis/*.py`.
- **Por dónde se llega**: `sldb graph path|cycles|order|components|central|similar|neighborhood`; HTTP `/graph/path|cycles|components|central|isolated|neighborhood`; MCP `neighbors`, `neighborhood`.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/store/test_graph_backend.py`, `tests/store/test_graph_analysis.py`, `tests/store/test_graph_neighborhood.py`.
- **Razón escrita**: `src/sldb/store/graph/backend/networkx_backend.py:9-10` ("The seam exists so that a future engine (Kùzu, Neo4j, Datalevin) can sit behind the same three methods"); `contracts/layers.toml:269-295` (deuda de frontera del eje).
- **Uso**: `graph_central` 3 módulos de `src`; IR importa `graph_path` (1); graph_ui consulta `/graph/central` y `/graph/path` (1 archivo c/u).

#### CAP-044 — Consulta estructurada de grafo, snapshot portable e ingesta de exportaciones
- **Capacidad**: ejecuta una consulta estructurada (JSON) con filtros de faceta y relación, guarda/carga el grafo portable (`GraphSnapshot`, node-link JSON) y convierte un export semántico en snapshot.
- **Eje**: `grafo`, `op_aristas`.
- **Dónde**: `src/sldb/api/graph/execute.py:13` (`execute_query`), `snapshot.py:17` (`snapshot_save`), `:43` (`ingest_sldb`), `store/graph/executor.py:13`, `store/graph/snapshot.py:13`, `store/graph/graph_io.py:12`.
- **Por dónde se llega**: `sldb graph get|list|query|snapshot|ingest-sldb`.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/store/test_graph_executor.py`, `tests/api/test_api_graph.py`, `tests/store/test_graph_io.py`.
- **Razón escrita**: ninguna.
- **Uso**: `execute_query` 5 módulos de `src`; graph_ui importa `GraphSnapshot`/`KnowledgeNode` (adaptador, `UIs/graph_ui/src/adapters/snapshot_adapter.py:7`); deskops importa `save_graph` (1).

#### CAP-045 — Grafo de proyecto declarado (documentos, archivos, aristas)
- **Capacidad**: construye el grafo que declara `project_graph` en `store.yaml`: documentos, archivos del proyecto, menciones y aristas declaradas, con nodos faltantes; no solo lo que está rastreado.
- **Eje**: `op_aristas`.
- **Dónde**: `src/sldb/api/edges/project_graph/store_project_graph.py:15` (`project_graph`), `project_graph.py:20`, `project_graph_config.py:27`, `file_nodes.py:15`, `line_mentions.py:10`.
- **Por dónde se llega**: `sldb graph project`; HTTP `/project-graph/nodes|edges|missing`.
- **Aplica a**: ambos (nodos de archivo: cualquier archivo del proyecto; verificado por `file_node.py`, `project_file_walk.py`).
- **Ejercida por tests**: sí, `tests/api/test_project_graph.py`, `tests/api/test_project_graph_config.py`.
- **Razón escrita**: `docs/architecture/project-graph.md` (no leído).
- **Uso**: 12 módulos de `src` por nombre; deskops importa `ProjectGraph` (2) y usa `project_graph` (5 archivos).

### G. Semántica, etiquetas, reglas y vistas

#### CAP-046 — DAG semántico de etiquetas: padres, equivalencias, jerarquía
- **Capacidad**: mantiene el DAG de etiquetas (el padre implícito por el nombre punteado más los padres declarados, sin ciclos), mapea equivalencias entre etiquetas locales y globales para consultas entre almacenes, y muestra un tag con sus ancestros y descendientes.
- **Eje**: `semantica`.
- **Dónde**: `src/sldb/store/semantic_parents.py:19`, `store/semantic.py:105`, `store/semantic_dag_graph.py`, `store/semantic_dag_sync.py:12`, `src/sldb/api/semantic/dag_writes.py:19`, `dag_reads.py:13`.
- **Por dónde se llega**: `sldb semantic parent|equivalent|show`, `sldb stores semantic-map`.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/api/test_api_semantic.py`, `tests/store/test_semantic_dag_walk.py`; `stores semantic-map` sin test (grep de `semantic-map` en `tests/` vacío).
- **Razón escrita**: `src/sldb/store/semantic_parents.py:1-7` ("with the two guards a DAG needs: no cycles, and no removing what the name will put back").
- **Uso**: `semantic_tag` 70 módulos por nombre (inflado: es un nombre de campo común); `add_semantic_parent` 4; deskops importa `flatten_model_semantics` (2); graph_ui 7 archivos por nombre.

#### CAP-047 — Espacios de etiquetas (namespaces) como familia de reglas, árbol de etiquetas
- **Capacidad**: declara espacios de etiquetas en `store.yaml` (jerárquicos, eje de carpeta, ancla), verifica las etiquetas de cada documento como reglas `builtin:tag_namespace:*` y las presenta como árbol con huérfanos.
- **Eje**: `reglas`.
- **Dónde**: `src/sldb/api/tags/tag_check.py:21`, `tag_tree.py:28`, `tag_folder.py:8`, `api/rules/builtin_tag_rules.py:26`, `api/stores/tag_namespace.py:22`.
- **Por dónde se llega**: `sldb tags namespaces|tree|check`.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/api/test_tags.py`, `tests/api/test_tags_scope.py`.
- **Razón escrita**: `contracts/layers.toml:569-575` (por qué `api/tags` está en `reglas` y no en `semantica`) y `docs/architecture/tags.md:1-3`.
- **Uso**: `tag_tree` 3 módulos de `src`; deskops importa `tag_tree`, `TagNamespace` (2 c/u); IR no.

#### CAP-048 — Evaluar reglas (RuleDoc) en escritura, transición y chequeo, incremental y a punto fijo
- **Capacidad**: evalúa `RuleDoc` con el lenguaje de predicados en tres momentos (`on_write`, `on_transition`, `on_check`), de forma incremental (conjunto sucio por hash de contrato) y hasta punto fijo; explica la evaluación de una regla sobre un documento.
- **Eje**: `reglas`.
- **Dónde**: `src/sldb/api/rules/rules_check.py:22`, `rules_explain.py:23`, `rules_on_write.py:33`, `rules_on_transition.py:23`, `rules_on_check.py:35`, `fixpoint.py:28`, `dirty_set.py:36`, `rule_cache.py`.
- **Por dónde se llega**: `sldb rules check|explain`; indirecto en toda escritura (on_write); MCP `apply_changes` ejecuta las `on_write`.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/api/test_rules_end_to_end.py`, `tests/api/test_rules_evaluation.py`, `tests/api/test_transaction_rules_dirty.py`; `check_on_write` y `mark_dirty` no los nombra ningún test (por nombre; cubiertos de forma indirecta, inferido).
- **Razón escrita**: `contracts/layers.toml:569-575`; `docs/architecture/rules.md` (no leído).
- **Uso**: `rules_check` 9 módulos de `src`; deskops importa `payload_findings` y `resolve_subject` (2 archivos); IR 1.

#### CAP-049 — Vistas compuestas (ViewDoc con secciones) y catálogo de vistas
- **Capacidad**: evalúa un `ViewDoc` con secciones sobre el almacén (filas, grupos, aristas, transiciones, reglas, revisión por hash) y lista el catálogo de vistas con sus parámetros.
- **Eje**: `vistas_compuestas`.
- **Dónde**: `src/sldb/api/views/run_view.py:25`, `list_views.py:21`, `view_revision.py`, `view_rows.py`, `view_groups.py`.
- **Por dónde se llega**: `sldb views run|list`; HTTP `/views`; MCP `list_views`, `resolve_view`.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/api/test_views.py`, `tests/api/test_run_view_reads.py`, `tests/api/test_view_doc.py`.
- **Razón escrita**: `contracts/layers.toml:582-587` (por qué no va en `vistas`); `docs/architecture/views.md` (no leído).
- **Uso**: `run_view` 8 módulos de `src`; deskops 1, IR 1, graph_ui 1 (por nombre).

### H. Notaciones y diagramas (vocabulario visual)

#### CAP-050 — Vocabulario visual como datos: notaciones, glifos, enlaces, paletas, specs de diagrama
- **Capacidad**: define como modelos pydantic y catálogos builtin las notaciones (UML, etc.), glifos, enlaces, paletas, vistas y 8+ clases de spec de diagrama (clase, secuencia, estado, actividad, componente, despliegue, matriz, base); incluye comprobador de `where` por puerto.
- **Eje**: `vocabulario_visual`.
- **Dónde**: `src/sldb/notations/` (catálogos builtin, `where_check.py:10`), `src/sldb/models/notation/`, `models/notation_models.py`.
- **Por dónde se llega**: `sldb notations list|validate`; HTTP `/notations`.
- **Aplica a**: indistinto (modelos de datos).
- **Ejercida por tests**: sí, `tests/notations/test_notation_models_and_builtins.py`, `tests/notations/test_spec_models_*.py`, `tests/notations/test_spec_validator.py`.
- **Razón escrita**: `contracts/layers.toml:550-554` ("Capa 0 a propósito: es vocabulario, no operación").
- **Uso**: IR importa `sldb.models.notation.diagram_specs.*` (5 líneas) y `sldb.notations` (1); `connect_where_check` aparece solo en `api/notations/__init__.py` (reexport); deskops no; graph_ui consulta `/notations` (28 archivos; aproximado, la cadena es corta).

#### CAP-051 — Resolver una notación sobre documentos y evaluar vistas de proyección
- **Capacidad**: resuelve una notación (o un `SpecDoc`) sobre los documentos del almacén produciendo nodos/aristas/estilos (resolved view), evalúa vistas de proyección y guarda una vista de proyección en el almacén.
- **Eje**: `vistas`.
- **Dónde**: `src/sldb/api/notations/resolve_view.py:32`, `notation_view.py`, `projection_view.py:50`, `projection_save.py:36`, `resolve_documents.py`, `legend.py:54`.
- **Por dónde se llega**: `sldb notations view|resolve`; HTTP `/notations/view`, `POST /notations/resolve`, `/views/projection`, `/views/projection/evaluate|save`.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/test_view_reports_unmatched_documents.py`, `tests/notations/test_notation_view_and_routes.py`.
- **Razón escrita**: `contracts/layers.toml:560` (SV02, D1) y `docs/architecture/notations-and-views.md` (no leído).
- **Uso**: `resolve_view` 9 módulos de `src`; IR importa `resolve_view`, `find_store`, `SpecSync` (4 líneas); graph_ui 4 archivos por nombre.

#### CAP-052 — Sincronizar notaciones, paletas y specs de diagrama con su catálogo
- **Capacidad**: sincroniza al almacén una notación, una paleta, specs de diagrama o un catálogo `vistas.yml`; verifica el catálogo; carga y valida specs desde archivo.
- **Eje**: `vistas`.
- **Dónde**: `src/sldb/api/notations/notation_sync.py:37` (`sync_notation`), `palette_sync.py:14`, `spec_catalog_sync.py:55`, `spec_catalog_check.py:31`, `spec_sync_docs.py:60`.
- **Por dónde se llega**: `sldb notations sync|validate`.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/notations/test_spec_catalog_sync.py`, `tests/notations/test_spec_sync.py`; `check_catalog` sin test por nombre (tests=0).
- **Razón escrita**: `contracts/layers.toml:560` (SV02, D1).
- **Uso**: `sync_catalog` 3 módulos de `src`; IR importa `load_spec`, `validate_spec`, `SpecSync`, `resolve_catalog_path` (≥5 líneas); deskops no.

#### CAP-053 — Compilar un spec de componentes desde un grafo o desde un árbol Python
- **Capacidad**: genera un spec de componentes (nodos, vínculos) desde un snapshot/índice de grafo o desde un árbol Python (`from-graph`).
- **Eje**: `vistas`, `adaptadores`.
- **Dónde**: `src/sldb/api/notations/component_spec_graph.py:19`, `component_spec_python.py:24`, `api/notations/component_spec_build.py`.
- **Por dónde se llega**: `sldb notations from-graph`.
- **Aplica a**: ambos (grafo de documentos o árbol de código Python).
- **Ejercida por tests**: sí, `tests/notations/test_component_spec_graph.py`, `tests/notations/test_component_spec_python.py`, `tests/notations/test_notations_from_graph_cli.py`.
- **Razón escrita**: ninguna.
- **Uso**: 2-3 módulos de `src`; IR importa `component_spec_from_graph`/`_python` por nombre (2 y 1 archivos).

### I. Recuperación por similitud y emparejamiento

#### CAP-054 — Corpus indexado de un almacén, similitud por coseno, auditoría del índice
- **Capacidad**: mantiene un corpus de documentos recuperables por similitud, con caché de vectores y auditoría (faltantes, rancios, huérfanos); sin embedder inyectado, degrada a `difflib`.
- **Eje**: `recuperacion`.
- **Dónde**: `src/sldb/api/corpus/corpus.py:24`, `corpus_audit.py:13`, `field_corpus.py:19`, `index_projection.py:17`, `api/matching/matcher.py:22`, `difflib_matcher.py:18`, `embedder_protocol.py:10`.
- **Por dónde se llega**: HTTP `POST /corpus/rank`, `/similar`; sin CLI. No hay implementación de `Embedder` en `src` (grep: solo protocolo y usos).
- **Aplica a**: indistinto (campos de documentos).
- **Ejercida por tests**: sí, `tests/test_field_corpus.py`, `tests/test_serve_corpus_similar.py`, `tests/matching/test_matching_fuzzy.py`.
- **Razón escrita**: `contracts/layers.toml:310-313` ("Sin dependencia externa declarada porque es un PUERTO … El eje mejor diseñado del sistema"); `api/corpus/corpus.py:1-7` ("which documents a consumer can retrieve by similarity, kept fresh against the store").
- **Uso**: `Corpus` 5 módulos de `src`; hermanos: IR e `Embedder` aparecen en `IR/src/specir/cli.py` (por nombre, no por importación de sldb); graph_ui: sin coincidencias en las rutas `/corpus/rank`, `/similar`.

#### CAP-055 — Emparejar átomos con elementos de diagrama (explícito y difuso) y cobertura por vista
- **Capacidad**: empareja átomos con elementos de un spec/vista por referencias explícitas y por similitud, y calcula la cobertura por vista; reporta átomos sin emparejar con findings.
- **Eje**: `recuperacion`.
- **Dónde**: `src/sldb/api/matching/explicit_atoms.py:56`, `explicit_refs.py:37`, `coverage.py:65`, `atoms_by_view.py:33`, `atom_ranking.py:28`, `spec_view.py:14`.
- **Por dónde se llega**: solo API interna (`sldb.api.matching`); sin CLI/HTTP/MCP (las sugerencias de señales MCP usan `api.matching`, `contracts/layers.toml:681`).
- **Aplica a**: indistinto (átomos del desk y specs de diagrama).
- **Ejercida por tests**: sí, `tests/matching/test_matching_explicit.py`, `tests/matching/test_matching_coverage.py`, `tests/matching/test_matching_refs.py`.
- **Razón escrita**: `contracts/layers.toml:675-676` (D4: "el emparejamiento de átomos con elementos de diagrama … avisa con findings").
- **Uso**: `build_coverage_by_view` 1 módulo de `src`; IR importa `sldb.api.matching` (1 línea).

### J. Código como superficie derivada y anclaje

#### CAP-056 — Leer código como símbolos con tree-sitter (Python, TypeScript/JavaScript, SQL)
- **Capacidad**: recorre un árbol de fuentes y devuelve hechos de símbolo (módulo, clases, funciones, métodos, componentes, hooks, tablas, vistas, índices, claves) con id calificado, span, docstring, firma, llamadas, importaciones, `source_hash` y relaciones.
- **Eje**: `codigo`.
- **Dónde**: `src/sldb/code/scan.py:31` (`scan_tree`), `:39` (`scan_file`), `code/lang_ts.py:26`, `code/lang_sql.py:43`, `code/runtime.py` (gramáticas por extensión), `code/files.py` (qué extensiones), `src/sldb/api/code/code_facts.py:15`.
- **Por dónde se llega**: API `sldb.api.code.code_facts`; sin CLI propia (se llega vía `anchors record|check`); sin HTTP.
- **Aplica a**: código (Python `.py`; `.ts/.tsx/.js/.jsx`; `.sql`). Discrepancia con la documentación: `contracts/layers.toml:419` y `contracts/identity.toml:40-41` solo declaran Python; el código además lee TS/JS y SQL (verificado en `code/files.py:1`, `code/runtime.py:13-15`).
- **Ejercida por tests**: sí, `tests/selfdoc/test_treesitter_symbols.py` (Python, TS/TSX, SQL; con `skipif` si faltan los extras `[code]`/`[postgres]`), `tests/code/test_py_call_args.py`. Las fixtures SQL y TS están en `tests/fixtures/treesitter/`.
- **Razón escrita**: `contracts/layers.toml:421` ("no importa nada de sldb: es la superficie de entrada del código, como `core/ast` lo es del Markdown") y `src/sldb/code/__init__.py:1-9`.
- **Uso**: `scan_tree` 3 módulos de `src`; `scan_ts_file`/`scan_sql_file` 1 módulo (`scan.py`); IR importa `code_facts` (6 líneas, el consumidor real); deskops no; graph_ui no.

#### CAP-057 — Huella por nodo de cada definición (firma, forma, cuerpo normalizado, docstring)
- **Capacidad**: calcula varias huellas por definición (firma, forma, cuerpo normalizado sin formato, docstring) para distinguir "cambió el cuerpo" de "solo el formato".
- **Eje**: `codigo`.
- **Dónde**: `src/sldb/code/fingerprints.py:22`, `code/ts_fingerprints.py:15`, `code/sql_fingerprints.py:16`.
- **Por dónde se llega**: dentro de cada hecho de `code_facts`; efecto visible en `anchors check`.
- **Aplica a**: código.
- **Ejercida por tests**: sí, `tests/selfdoc/test_fingerprints.py`, `tests/api/test_anchors.py` (regla 1: "docstring and body are distinct nodes and formatting is not a mutation").
- **Razón escrita**: `docs/architecture/code-anchoring.md:3-6` (fingerprints sldb: "la firma y el docstring; el cuerpo normalizado es nuevo aquí", citado de `src/sldb/code/__init__.py:8-9`).
- **Uso**: `fingerprints` 13 módulos por nombre (inflado); IR 3 archivos por nombre.

#### CAP-058 — Anclar una afirmación a un símbolo de código: grabar, comprobar, reconectar
- **Capacidad**: graba lo visto de un símbolo (`code:<ruta>::<nombre>`) como `CodeAnchorDoc` firmado; comprueba todos los anclajes contra el código actual (intacto, cambiado, reconectado tras un renombre, perdido o ambiguo con candidatos); solo `--record` escribe.
- **Eje**: `anclaje`.
- **Dónde**: `src/sldb/api/anchors/record_anchor.py:16`, `check_anchors.py:21`, `reconnect.py:15`, `anchor_docs.py`, `src/sldb/models/code_anchor_doc.py`, `models/anchor_state.py`.
- **Por dónde se llega**: `sldb anchors record|check [--record]`; MCP `anchors_resolve`; HTTP no.
- **Aplica a**: código (Python, TS/JS, SQL; verificado en `tests/api/test_anchors.py:153-236`).
- **Ejercida por tests**: sí, `tests/api/test_anchors.py`.
- **Razón escrita**: `docs/architecture/anchoring.md:9` ("Anclar es fundamentar una afirmación en su fuente: «esto lo digo porque está dicho allá»") y `contracts/layers.toml:427`.
- **Uso**: `record_anchor` 4 módulos de `src`; IR importa `record_anchor`, `check_anchors`, `write_anchor` (3 líneas); deskops 0 importaciones directas (inferido: solo avisado por inbox, `code-anchoring.md:3-5`); graph_ui no.

#### CAP-059 — Anclas dentro de documentos y alcance de una etiqueta
- **Capacidad**: ancla una afirmación a un fragmento de otro documento (doc anchors, con `pinned` por hash), comprueba su estado como alertas, y proyecta esas anclas como aristas.
- **Eje**: `anclaje`, `indice_de_aristas`.
- **Dónde**: `src/sldb/api/anchors/check_doc_anchors.py:29`, `api/documents/doc_anchor_pinning.py`, `store/edge_index/doc_anchor_edges.py:19`, `models/doc_anchor_value.py`, `models/anchor_doc.py`, `api/anchors/tag_reach.py:10`.
- **Por dónde se llega**: `sldb anchors check` (documento + código, `cli/commands/anchors.py:1-2`).
- **Aplica a**: Markdown / documentos de cualquier modelo.
- **Ejercida por tests**: sí, `tests/api/test_doc_anchors.py`, `tests/store/test_edge_anchor_targets.py`.
- **Razón escrita**: `docs/architecture/anchoring.md` (sección 1 y 3; la "vía documento"; leída solo la sección 1).
- **Uso**: `check_doc_anchors` 5 módulos de `src`; deskops 1 archivo por nombre; IR no.

#### CAP-060 — Resolver punteros de anclaje en consultas (`anchors_resolve`)
- **Capacidad**: dada una referencia a un símbolo, un documento o una etiqueta, devuelve los anclajes y su estado leyendo el DAG semántico y los documentos.
- **Eje**: `anclaje`, `mcp`.
- **Dónde**: `src/sldb/api/anchors/resolve_pointers.py:24`, `src/sldb/mcp/read/tools.py:64`.
- **Por dónde se llega**: MCP `anchors_resolve`; `--where` con punteros (`tests/test_where_pointers_resolve.py`).
- **Aplica a**: ambos (símbolos de código y documentos).
- **Ejercida por tests**: sí, `tests/test_where_pointers_resolve.py`, `tests/mcp/test_read_tools.py`.
- **Razón escrita**: ninguna.
- **Uso**: 5 módulos de `src`; hermanos no.

#### CAP-061 — Derivar documentos de símbolos Python con `ast` (selfdoc)
- **Capacidad**: escanea fuente Python con `ast` sin importarla y planifica/sincroniza documentos `PythonSymbolDoc` (id estable, propósito del docstring, etiquetas heredadas por paquete, reexports, relaciones), y comprueba la deriva con la documentación.
- **Eje**: `adaptadores`.
- **Dónde**: `src/sldb/selfdoc/python_scanner.py:11` (`PythonScanner`), `python_materialize.py:20`, `python_source_graph.py:12`, `python_tag_inheritance.py:17`, `python_reexports.py`, `python_purpose.py`, `python_doc_ids.py`, `src/sldb/cli/commands/selfdoc_python.py`.
- **Por dónde se llega**: `sldb selfdoc python-scan|python-sync|python-check`.
- **Aplica a**: código (Python solamente).
- **Ejercida por tests**: sí, `tests/selfdoc/test_python_scanner.py`, `tests/selfdoc/test_python_doc_ids.py`, `tests/selfdoc/test_tag_inheritance.py`.
- **Razón escrita**: `contracts/layers.toml:642` y `:645-663` (`adaptadores_recursion`: "Un adaptador nuevo —otro lenguaje— se repara DENTRO de `adaptadores`").
- **Uso**: `PythonScanner` 2 módulos de `src`; deskops usa `effective_tags` (1 archivo por nombre); IR no.

#### CAP-062 — Derivar documentos de la interfaz de línea de comandos (argparse)
- **Capacidad**: recorre un `ArgumentParser` (comandos, argumentos, restricciones) y deriva `CliCommandDoc` y la referencia CLI; `check` detecta deriva entre el parser y el documento del árbol CLI.
- **Eje**: `adaptadores`.
- **Dónde**: `src/sldb/selfdoc/parser.py:9` (`ParserScanner`), `materialize.py:15`, `cli_tree.py:24`, `:78` (`compare`), `report.py:17`, `report_findings.py`, `projection.py:9`.
- **Por dónde se llega**: `sldb selfdoc scan|sync|check`.
- **Aplica a**: código (interfaces argparse).
- **Ejercida por tests**: sí, `tests/selfdoc/test_parser.py`, `tests/selfdoc/test_preflight.py`, `tests/selfdoc/test_sync.py`.
- **Razón escrita**: `contracts/layers.toml:642`; `docs/architecture/current-cli-tree.md`.
- **Uso**: `ParserScanner` 2 módulos de `src`; hermanos no.

#### CAP-063 — Derivar documentos de comandos click
- **Capacidad**: escáner de comandos click, escrito completo pero sin invocar desde ninguna parte.
- **Eje**: `adaptadores`.
- **Dónde**: `src/sldb/selfdoc/click_scanner.py:68` (`ClickScanner`).
- **Por dónde se llega**: sin superficie.
- **Aplica a**: código (click).
- **Ejercida por tests**: no (grep de `ClickScanner`/`click_scanner` en `src/` y `tests/`: solo el propio archivo).
- **Razón escrita**: `contracts/layers.toml:493-515` (`axis_debt` "adaptador-sin-uso": "parece una capacidad y es un error de importación esperando"). Es de la misma lista que `Implementado y sin uso`.
- **Uso**: 0 módulos fuera del propio archivo; `contracts/identity.toml:39` lo cuenta como superficie derivada ("click").

### K. Modelos: registro, borradores, creación

#### CAP-064 — Registrar, describir, actualizar y quitar modelos
- **Capacidad**: registra una clase `module:Class` como contrato del almacén (índice, plantilla, hashes), la describe (campos, linaje), actualiza hashes al cambiar el contrato, la quita y resuelve modelos de almacenes vinculados.
- **Eje**: `op_modelos`.
- **Dónde**: `src/sldb/api/model_registry/add_model.py:18`, `describe_model.py:21`, `reindex_model.py:17`, `remove_model.py:20`, `model_lineage.py:11`, `federated_lookup.py`.
- **Por dónde se llega**: `sldb models add|update|remove|list|show|check`; HTTP `/models`, `/models/detail`; MCP `list_models`, `describe_model`.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/api/test_api_models.py`, `tests/api/test_model_lifecycle.py`, `tests/api/test_remove_model.py`.
- **Razón escrita**: `contracts/layers.toml:398` ("resolver, registrar, describir y editar contratos de modelo en borrador").
- **Uso**: `add_model` 17 módulos de `src`, 79 tests; deskops importa `add_model` (4 líneas); IR 4 archivos, graph_ui 8 (por nombre).

#### CAP-065 — Editar contratos de modelo mediante borradores (campos, plantilla, metadatos) y promoverlos
- **Capacidad**: edita el código fuente de un modelo en borrador (AST de Python: agregar/quitar campo, editar plantilla y metadatos), lo valida (incluida la ida y vuelta con documentos) y lo promueve o restaura.
- **Eje**: `op_modelos`.
- **Dónde**: `src/sldb/api/model_drafts/field_drafts.py:26`, `template_drafts.py:13`, `metadata_drafts.py:14`, `draft_validation.py:21`, `:34` (`promote_model_draft`), `source_editing.py:14`, `draft_restore.py`.
- **Por dónde se llega**: `sldb models fields|template|metadata|validate`; HTTP `/models/fields-add|fields-remove|template-edit|metadata-edit|validate|promote`.
- **Aplica a**: código (edita fuente Python de modelos con `ast`; `contracts/layers.toml:391-396`).
- **Ejercida por tests**: sí, `tests/api/test_api_model_drafts.py`, `tests/api/test_model_metadata_drafts.py`, `tests/api/test_field_blocks.py`.
- **Razón escrita**: `contracts/layers.toml:391-396` ("aquél LEE código para derivar documentos, éste lo EDITA para modificar un contrato en borrador").
- **Uso**: `add_model_field` 5 módulos de `src`; graph_ui 1 archivo por nombre.

#### CAP-066 — Generar un modelo `StructuredNLDoc` desde una declaración de campos
- **Capacidad**: genera el módulo Python de un modelo desde una declaración de campos y valida su ejemplo de ida y vuelta.
- **Eje**: `op_modelos`.
- **Dónde**: `src/sldb/api/model_create/create_model.py:21`, `field_decl.py`, `model_check.py:20`, `model_generation.py`.
- **Por dónde se llega**: `sldb models create`; HTTP `POST /models/create`.
- **Aplica a**: código (genera Python).
- **Ejercida por tests**: sí, `tests/api/test_model_metadata_drafts.py` (por nombre `create_model`; 2 archivos).
- **Razón escrita**: ninguna.
- **Uso**: `create_model` 5 módulos de `src`; hermanos no.

#### CAP-067 — Esquema del almacén y de campos de un modelo (para editores)
- **Capacidad**: describe el esquema del almacén (modelos, campos, tipos, relaciones) y de cada campo de un modelo, incluidos modelos no importables (marcados no disponibles).
- **Eje**: `op_modelos`.
- **Dónde**: `src/sldb/api/schema/store_schema.py:19`, `describe_field.py:11`, `unavailable_model.py`, `src/sldb/cli/serve/schema.py:25`.
- **Por dónde se llega**: HTTP `/schema`; `sldb ast schema`; MCP `describe_model`.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/api/test_machine_editor_schema.py`, `tests/api/test_store_ast_unimportable_model.py`.
- **Razón escrita**: ninguna.
- **Uso**: `store_schema` 2 módulos de `src`; graph_ui consulta `/schema` (9 menciones, aprox.).

#### CAP-068 — Predicados semánticos de enlace (definiciones versionadas en el almacén)
- **Capacidad**: registra, valida, sincroniza (desde un archivo versionado), exporta y quita definiciones de predicados de enlace semántico.
- **Eje**: `federacion`.
- **Dónde**: `src/sldb/store/predicates.py:23`, `:31`, `:44`, `src/sldb/cli/commands/predicates.py:15`, `predicates_file.py`.
- **Por dónde se llega**: `sldb predicates add|list|show|validate|remove|sync|export`.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/test_predicates_cli.py`.
- **Razón escrita**: ninguna.
- **Uso**: `validate_predicates` 2 módulos de `src`; hermanos no.

### L. Superficies de transporte y utilidades

#### CAP-069 — Servidor HTTP del almacén (`sldb serve`)
- **Capacidad**: sirve el almacén por HTTP JSON (lecturas y escrituras) con CORS opcional y token bearer opcional; no reimplementa lógica: delega en `sldb.api`.
- **Eje**: transporte (`cli`; no figura entre los 32 ejes, `cli` es paquete del contrato de capas).
- **Dónde**: `src/sldb/cli/serve/http_server.py:22` (`build_handler`), `routes.py:38`, `:53`, `:112`, `auth.py`, `cli/commands/serve.py:12`. Rutas verificadas: 45 (`/health`, `/schema`, `/graph`, `/semantic-export`, `/edges*`, `/graph/*`, `/project-graph/*`, `/document*`, `/docs*`, `/models*`, `/notations*`, `/views*`, `/lint`, `/stores*`, `/corpus/rank`, `/similar`, `/fields`, `/sections`, `/ast`, `/find`, `/extract*`, `/render`, `/save`).
- **Por dónde se llega**: `sldb serve`.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/test_serve.py`, `tests/test_serve_auth.py`, `tests/security/test_guard_serve.py`.
- **Razón escrita**: `src/sldb/cli/serve/http_server.py:1-8` ("one handler bound to the real store … so the server never reimplements store logic").
- **Uso**: consumidor principal: `UIs/graph_ui` (10 menciones a `sldb serve`, y rutas `/graph`, `/models`, `/find`, `/edges`, `/stores/check`, `/schema`, `/save`); deskops/IR no.

#### CAP-070 — Servidor MCP del almacén por stdio, con niveles de escritura y señales
- **Capacidad**: sirve el almacén a un agente MCP: 12 herramientas de lectura (`list_models`, `describe_model`, `list_relation_types`, `describe_relation_type`, `read_document`, `select_documents`, `neighbors`, `neighborhood`, `list_views`, `resolve_view`, `anchors_resolve`, `check_integrity`), `list_signals`, y en nivel ≥1 `propose_changes`, `apply_changes`, `undo_changes`; el nivel lo fija el servidor, no la llamada; registra como señal lo que se pide y no existe; admite extensiones de consumidores.
- **Eje**: `mcp`.
- **Dónde**: `src/sldb/mcp/server.py:39` (`build_server`), `registry.py:19`, `:26`, `read/tools.py:24-68`, `write/tools.py:38`, `:50`, `write/undo.py:22`, `signals/tools.py:18`, `mutability.py:23`, `extension.py:21`, `changes/*.py`.
- **Por dónde se llega**: `sldb mcp --store … [--level 0|1|2] [--extension MODULE:FUNCTION]`.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/mcp/test_read_tools.py`, `test_write_tools.py`, `test_signals.py`, `test_extension.py`, `test_mutability.py`, `test_no_writes.py`, `test_dry_run.py`, `tests/mcp/test_cli_mcp.py`.
- **Razón escrita**: `contracts/layers.toml:344-351` ("Transporte, como `cli`: traduce entre un agente y las operaciones de `api`, y no contiene lógica que un programa necesite … Migrado del servidor MCP de specIR").
- **Uso**: `build_server` 1 módulo de `src` (`mcp/server.py` se carga con import diferido desde la CLI, `contracts/layers.toml:670`); IR importa `sldb.mcp.server`, `registry.READ_ONLY`, `paging`, `mutability.READ`, `changes` (5 líneas, vía su propio servidor); deskops no; graph_ui no.

#### CAP-071 — Superficie de direcciones heredada (`legacy`: ls/get/glob/find sobre `st.{Modelo}.doc.campo`)
- **Capacidad**: lista, lee, expande comodines y filtra nodos crudos por una dirección `st.<Modelo>.<doc>.<campo>`; incluye `recover` y `compose`.
- **Eje**: `op_documentos`.
- **Dónde**: `src/sldb/cli/commands/legacy.py:9` (`LegacyCLI`), `src/sldb/api/records/iter_records.py:11`.
- **Por dónde se llega**: `sldb legacy ls|get|glob|find|recover|compose`.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/test_address_surface.py`.
- **Razón escrita**: ninguna encontrada; `docs/architecture/one-address-grammar-two-spaces.md` (no leído) trata las direcciones.
- **Uso**: solo la CLI; hermanos no.

#### CAP-072 — Lint de rutas citadas y ruido estructural en Markdown
- **Capacidad**: revisa un archivo o texto Markdown: rutas citadas inexistentes (alerta `lost`), ruido estructural (error) y niveles de lint.
- **Eje**: `op_documentos`.
- **Dónde**: `src/sldb/cli/commands/lint.py:17` (`lint_path`), `:49` (`lint_text`), `:74` (`lint_cli`).
- **Por dónde se llega**: `sldb` (comando oculto; sale en `--help` del parser: `_lint(s)` en `cli/parsers/misc.py:6`); HTTP `/lint`.
- **Aplica a**: Markdown.
- **Ejercida por tests**: sí, `tests/test_lint_levels.py`.
- **Razón escrita**: `docs/architecture/code-anchoring.md:11-12` ("En `lint`, una ruta citada que no existe es la alerta `lost`. El ruido estructural sigue siendo error.").
- **Uso**: solo la CLI y la ruta `/lint`; hermanos no.

#### CAP-073 — Bandeja de entrada del desk (`inbox`)
- **Capacidad**: escribe notas ("unclear"/"suggestion") en `desk/inbox/`, las lista y las muestra; rastrea la nota como documento si hay almacén.
- **Eje**: sin eje (herramienta del flujo de trabajo del repo).
- **Dónde**: `src/sldb/cli/commands/inbox.py:7` (`InboxCLI`), `inbox_create.py`, `inbox_list.py`, `inbox_show.py`.
- **Por dónde se llega**: `sldb inbox`.
- **Aplica a**: Markdown.
- **Ejercida por tests**: sí, `tests/inbox_note_fixture_models.py`, `tests/test_literal_paragraph_anchor.py` (por nombre; no abrí).
- **Razón escrita**: ninguna.
- **Uso**: solo la CLI; deskops no importa `sldb.cli.commands.inbox` (grep de imports: 0).

#### CAP-074 — Banco de medición de la CLI (`bench`)
- **Capacidad**: mide operaciones de la CLI sobre una copia del desk (reloj, caches purgadas, documento tocado) y escribe un informe.
- **Eje**: sin eje.
- **Dónde**: `src/sldb/cli/bench/runner.py:14` (`BenchRunner`), `measure.py:12`, `desks.py`, `report.py`, `cli/commands/bench.py:13`.
- **Por dónde se llega**: `sldb bench` (comando oculto en el parser).
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/test_bench_cli.py`, `tests/test_bench_measure.py`.
- **Razón escrita**: ninguna.
- **Uso**: solo la CLI; hermanos no. (`bench_meta` llama `deskops_meta`: conoce a deskops; `src/sldb/cli/bench/meta.py:38`, leído por la firma, no el cuerpo; duda del extractor.)

#### CAP-075 — Ayuda y preguntas frecuentes de la CLI, inicialización y ejemplo
- **Capacidad**: `help` (guía curada por tema), `faq` (respuestas por pregunta), `init`, `example` (puesta en marcha).
- **Eje**: sin eje (transporte).
- **Dónde**: `src/sldb/cli/commands/help.py:6`, `faq.py`, `init.py:7`, `help_texts*.py`.
- **Por dónde se llega**: `sldb help|faq|init|example`.
- **Aplica a**: indistinto.
- **Ejercida por tests**: sí, `tests/test_cli_v2.py`, `tests/test_cli_every_command_has_a_handler.py`.
- **Razón escrita**: ninguna.
- **Uso**: solo la CLI.

## Declarado y no encontrado

1. **Una segunda superficie autorada.** `contracts/identity.toml:36-41` (`[surfaces]`, nota) y `contracts/layers.toml:517-531` (`axis_debt` `superficie-autorada-unica`) declaran la abstracción `BaseASTHandler` y dicen que solo hay una implementación concreta. Código: `src/sldb/core/ast/base_ast_handler.py:5` y `markdown_ast_handler.py:7` (única subclase, grep). Declarado como "capacidad declarada y no verificada" por los propios contratos.
2. **"El núcleo no distingue entre las dos" superficies.** `contracts/identity.toml:15-17` y `README.md:20-22`. Comprobado: `code/`, `selfdoc/`, `api/code/`, `api/anchors/` no importan `core/ast` ni `core/ir` (grep vacío); `MeaningNode`/`SurfaceNode` solo los construye `api/records/build_ir.py:9` (Markdown). La indistinción real está en el almacén (los símbolos son documentos `PythonSymbolDoc`, `models/python_symbol_doc.py:9`, con plantilla Markdown) y en la lista plana de hechos de `code/facts.py`. No encontré un árbol común de código y Markdown. duda del extractor: puede que "núcleo" signifique el almacén y no `core/`.
3. **"Reversibles a su superficie" para el código derivado.** `contracts/identity.toml:7-9` ("anclados a su origen y reversibles a su superficie"). Para Markdown existe (CAP-005). Para código no encontré ninguna ruta de código → fuente: `code/` solo lee; `selfdoc/` solo escribe documentos; `api/model_drafts/source_editing.py:14` edita fuente de modelos (otra cosa). Sin test de "reversible" sobre código.
4. **Anclaje a un resultado ejecutado.** `docs/spec/principios/metodologia.md` (paso 3) lo nombra como "principio sin capacidad". Verificado: `anchoring.md`/`code-anchoring.md` y `api/anchors/` anclan a símbolos de código y a fragmentos de documento; ningún módulo ancla a una salida de ejecución. (El contenido de `anchoring.md` se leyó solo en la sección 1.)
5. **Ejes con auditoría y regulación propias.** `contracts/layers.toml:748-765` (`unit_gap`): `tests/<unidad>/` que corra sola y reglas por unidad. Verificado: `tests/` tiene carpetas `api`, `cli`, `code`, `matching`, `mcp`, `notations`, `security`, `segments`, `selfdoc`, `store` (10) más 54 archivos sueltos; no existe `tests/core/` ni `tests/runtime/`. `representacion` (CAP-002) no tiene prueba directa.
6. **`compose_document` "construida y no expuesta".** `contracts/layers.toml:715-720`. El código la tiene expuesta: `sldb docs compose` y `sldb legacy compose` (`python -m sldb docs --help`). El comentario del contrato está desactualizado; no es una capacidad faltante sino un contrato viejo. Lo mismo `README.md:25-26`, "24 axes, five viable units": el mapa tiene 32 ejes y siete unidades.
7. **Soporte de TS/JS y SQL no declarado.** Al revés: `contracts/identity.toml:39-41` y `layers.toml:419` solo mencionan Python/argparse/click, y el código lee TS/JS y SQL (CAP-056). No es "declarado y no encontrado", pero la discrepancia afecta a cualquier lista de superficies derivadas.
8. **`journal` como capacidad.** `contracts/layers.toml:317-321` aún describe `bitacora` con `store/journal`, `api/journal.py`; el código de `api/journal.py:1-6` dice que la bitácora de escritura está retirada y devuelve listas vacías (`journal`, `verify_journal`, `doc_hashes`). Lo vivo es `store/write_journal.py` (CAP-030). `sldb journal` solo imprime el aviso (`cli/commands/journal.py:1-9`).
9. **`recuperacion` con un `Embedder` real.** `contracts/layers.toml:308-313` ("similitud aproximada por coseno, con caché de vectores") y `:678`. Verificado: hay protocolo (`api/matching/embedder_protocol.py:10`) y fallback `difflib` (`difflib_matcher.py:18`); no hay ninguna implementación de `Embedder` en `src/sldb`. Es un puerto sin adaptador en este repo (por diseño, `layers.toml:310-313`); lo vivo hoy es el fallback.
10. **`stores semantic-map`** (`cli/parsers/stores.py:62`, y duplicado oculto en `cli/parsers/hidden.py:40`) existe y no tiene ningún test (grep de `semantic-map` y `semantic_map` en `tests/`: vacío).

## Implementado y sin uso

Criterio: un símbolo público de nivel superior cuyo nombre no aparece en ningún otro archivo de `src/` (excluidos `__init__.py`), ni en `tests/`, ni en `deskops/`, `IR/` o `UIs/graph_ui/src`, y aparece una sola vez en su archivo (script de lectura de nombres; aproximado, sin ver llamadas por `getattr` ni reexports). Resultado: 23 símbolos; abajo los que interpreto como capacidad sin llamador. Los que solo se reexportan desde un `__init__.py` los marco "solo reexportado".

1. `ClickScanner` en `src/sldb/selfdoc/click_scanner.py:68`: ya declarado como deuda en `contracts/layers.toml:493-515`; importa `click` sin `try` y `click` no es dependencia (verificado leyendo el contrato; no ejecuté la importación). Sin superficie, sin test.
2. `validate_edge_index` en `src/sldb/store/edge_index/validation.py:28`: la versión por almacén `validate_edge_index_by_store` y `untracked_builtins` sí se usan (`cli/commands/edges.py:52`); esta no.
3. `apply_batches` en `src/sldb/api/documents/apply_batch.py:76`: solo reexportada en `api/__init__.py`.
4. `render_markdown` en `src/sldb/runtime/validation.py:88`: la usan sus hermanas `render_model_markdown` (deskops, 5 veces); esta no.
5. `schema_snapshot` en `src/sldb/api/schema/describe_field.py:23` y `schema_models` en `src/sldb/cli/serve/schema.py:25`: sin llamadores.
6. `field_label` en `src/sldb/api/documents/payload_diff.py:32`, `missing_fields` en `api/model_drafts/backfill.py:97`, `field_block_source` en `api/model_drafts/field_blocks.py:74`, `fill_braces` en `store/query_engine/where_subject.py:19`, `accepts_recorder` en `core/renderer_engine/payload_call.py:31`, `target_write` en `store/source_guard.py:59`: funciones auxiliares públicas sin llamador (pudieron quedar sin uso tras un refactor; inferido).
7. `fields_text` en `src/sldb/api/corpus/index_projection.py:17` y `QueryResult` en `store/graph/query_result.py:12`: solo reexportados en su `__init__.py`.
8. `level_of` en `src/sldb/mcp/changes/typed.py:27`: solo reexportada.
9. `NodeData` en `core/contracts/node_data.py:5`, `RenderContext` en `core/contracts/render_context.py:4`: solo reexportados en `core/contracts/__init__.py`.
10. `guarded_load`, `DocumentsIndexIO`, `ModelsIndexIO`, `SemanticDAGIO`, `SemanticIndexIO`, `StoreIOLock` en `src/sldb/store/io/` (`derived_guard.py:26`, `documents_index.py:28`, `models_index.py:28`, `semantic_dag.py:28`, `semantic_index.py:42`, `lock.py:40`): solo reexportados en `store/io/__init__.py`; duda del extractor: pueden usarse por clase vía `StoreIO` indirecto.
11. `connect_where_check` en `src/sldb/notations/where_check.py:10`: solo reexportado en `api/notations/__init__.py`. El puerto que `layers.toml:550-554` describe como conectado por `api/notations`: el conteo por nombre no ve la conexión; no puedo afirmar que esté sin uso (duda del extractor).
12. Capacidades sin consumidor externo pero con CLI/tests (no son "sin uso" estrictamente; las dejo anotadas): `audit_links` (`links/audit.py:10`, src=2, tests=0), `check_on_write`/`mark_dirty` (cubiertas solo por flujo), `stamp_evidence` (src=1, tests=0).

## Duplicados

1. **Escribir equivalencias semánticas, dos comportamientos.** `sldb stores semantic-map` (`src/sldb/cli/commands/store_semantic_map.py:7`) escribe la equivalencia en las dos direcciones y no refresca el índice de aristas; `sldb semantic equivalent` (`src/sldb/cli/commands/semantic.py:30` → `src/sldb/api/semantic/dag_writes.py:41`) la escribe en una sola dirección (local → global), devuelve si cambió y refresca las aristas (`_refreshing`, `dag_writes.py:55`). Además existe una tercera copia: `store/semantic.py:105` (`add_semantic_equivalence`, sin protección de duplicados). El docstring de `dag_writes.py:43-44` dice "The store function this wraps existed for a long time with no caller at all".
2. **Dos lectores de símbolos de Python con comportamiento distinto.** `PythonScanner` (`src/sldb/selfdoc/python_scanner.py:11`, módulo `ast`; produce `PythonSymbol` → documentos `PythonSymbolDoc`) y `scan_tree`/`_scan_python` (`src/sldb/code/scan.py:31`, `:49`, tree-sitter; produce hechos con span, fingerprints, llamadas, sentencias y ids con `~2`). Un test de "acuerdo" los compara en un subconjunto (`tests/selfdoc/test_treesitter_agreement.py:1-2`: "same symbols, same docstrings, same start lines"), pero el segundo produce hechos que el primero no (statements, calls, fingerprints; verificado en `code/py_statements.py`, `code/py_calls.py`). Los dos viven en ejes distintos (`adaptadores` y `codigo`) y tienen su propia noción de id (`selfdoc/python_doc_ids.py`, `code/ids.py`).
3. **Tres funciones llamadas "contrato", tres hashes distintos.** `hash_model_contract` (`src/sldb/store/hashing.py:80`: hash de campos con tipo, plantilla, familia, semántica, bases, referencias, contención, composiciones); `contract_signature` (`src/sldb/store/model_contract.py:90`: nombres de campos y de siete atributos declarados, para decidir si hay que reproyectar los shards); `contract_hash` (`src/sldb/store/graph/language/contract_hash.py:13`: sha256 de líneas `<campo>=<hash>` sobre los campos de `__contract__` del documento, para reglas). Mismo nombre, tres cálculos; ninguno llama a otro.
4. **Tres lectores de encabezados/secciones de Markdown con reglas distintas.** `markdown-it` en `store/section_rebuild.py:23` (secciones con slug `re.sub(r"[^a-z0-9]+", "-", …)`, `:13`); `AST_Handler` en `api/documents/heading_scan.py:14` (`scan_headings`); regex ATX en `links/sections.py:6` (`_HEADING`, `extract_section`, con manejo de código cercado). Dos funciones de slug distintas: `store/section_rebuild.py:12` (`_slugify`, solo ASCII alfanumérico) y `links/render.py:20` (`_slug`, conserva `\w` y guiones: distinto resultado para acentos y símbolos).
5. **`reconcile_catalog` con dos significados.** `store/catalog_reconcile.py:11` (`sldb stores reconcile`: reconcilia un catálogo de almacenes contra un subárbol) y `api/notations/spec_catalog_sync.py:36` (reconcilia el catálogo de specs de diagrama con el almacén). Mismo nombre en dos ejes (`op_almacen`, `vistas`); no se llaman entre sí.
6. **`mark_dirty`/`invalidate` en dos conjuntos sucios.** `store/documents_dirty.py:24`/`:33` (documentos sucios para el hash incremental, persistido) y `api/rules/dirty_set.py:36` (nodos sucios para reglas incrementales, firma en `:57`). Mismo vocabulario, dos estructuras y dos persistencias; un tercer `invalidate` en `store/documents_hash.py:39`.
7. **Orden de comandos duplicado en el parser.** `semantic-map` se registra dos veces: `cli/parsers/stores.py:62` y `cli/parsers/hidden.py:40` (mismo texto de ayuda). Verificado por lectura; el efecto en `argparse` no lo probé (duda del extractor: el segundo puede ser el alias oculto de un comando antiguo).
8. **`neighborhood` en dos capas.** `store/graph/neighborhood.py:8`/`:20` (sobre el índice) y `api/graph/neighborhood.py:12`/`:17` (carga el índice y delega): es un envoltorio, no duplicado de comportamiento. Lo dejo anotado porque el nombre se repite y porque el conteo por nombre lo duplica.

## Lo que no revisé

- No leí cuerpos de funciones salvo donde cito líneas; la capacidad de cada ficha se infiere del nombre, la firma, el docstring y los tests nombrados. Los números de línea son del entry point; no verifiqué que cada ruta de archivo de la columna "Dónde" haga lo que dice más allá de lo citado.
- No ejecuté ningún comando de `sldb` salvo `--help`; no ejecuté la suite de tests. "Ejercida por tests: sí" significa que existe un test que nombra el símbolo o el comando; no comprobé que pase ni lo que afirma. Tests con `skipif` por extras (`[code]`, `[postgres]`) pueden no correr en un entorno limpio.
- No leí: `docs/architecture/*.md` más allá de las líneas que cito (tags, transactions, anchoring sección 1, code-anchoring cabecera, segments); `desk/atoms/`; `propuesta/`; los 125 documentos de `docs/`.
- No revisé a fondo: los modelos builtin de `models/` (solo `structured_doc`, `python_symbol_doc`, `code_anchor_doc`, `provenance`), las 17+ clases de spec en `models/notation/diagram_specs`, `api/edges/project_graph/` (43 archivos, solo por nombres), `api/matching/` y `api/corpus/` más allá de la API, `cli/commands/explore_*`, `faq`, `help_texts*`.
- Los conteos de uso son por nombre de símbolo (sin resolver imports); los números de deskops/IR/graph_ui son los de grep de `from sldb… import` (deskops, IR) y de cadenas de rutas (graph_ui); no leí el código JS de graph_ui y no distinguí rutas reales de coincidencias de texto (por eso `/lint`, `/stores`, `/ast`, `/sections` tienen cuentas altas que son ruido).
- `UIs/graph_ui` no importa sldb como paquete Python salvo el adaptador citado; si usa la CLI `sldb` en runtime lo vi solo por menciones (10 de `sldb serve`, 2 de `sldb notations sync`).
- No revisé `tools/check_identity.py` ni `tools/check_layers.py` (solo `check_axes.py`); no medí tamaño o estado de `deskops`/`IR` más allá del grep.
- Total: 75 fichas, CAP-001 a CAP-075.
