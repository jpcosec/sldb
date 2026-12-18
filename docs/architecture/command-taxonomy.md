# Taxonomía de comandos

Fecha: 2026-11-27. Estado: **propuesta para que JP la apruebe**. Es el paso 1 del ADR
[One Command Taxonomy, Served By FastMCP](one-command-taxonomy-served-by-fastmcp.md). Es un
inventario y no cambia comportamiento. Quitar de la CLI lo marcado es otra tarea, la de la CLI
alineada con esta tabla.

## Cómo se lee

Cada operación de sldb aparece una vez, con el nombre que tiene hoy en cada una de las cuatro
caras: `sldb.api`, la CLI, `sldb serve` y `sldb mcp`. Un nombre que no es una operación (alias,
ayuda, ayudante interno, tipo de dato) está en la lista final "Sin operación", con su motivo.
`test/project/test_command_taxonomy.py` compara este documento con el código: falla si una cara tiene
un nombre que no está aquí, o si aquí hay un nombre que la cara ya no tiene.

Criterio (JP, 2026-11-27): la tabla ordena, no conserva. Que alguien use un comando no es
razón para dejarlo; si otra operación hace lo mismo, se marca para reemplazo. Una operación
queda si es un sustantivo y un verbo propios, no por existir hoy en una cara.

Las operaciones siguen los ejes de JP del registro
[`ejes-y-anillos-de-operaciones`](../../desk/drawer/plans/ejes-y-anillos-de-operaciones/README.md):
cada tipo de nodo y de arista admite crear, leer, cambiar y borrar; hay operaciones sobre el
store entero; y la navegación es una sola (partir de una dirección, seguir aristas, filtrar con
el lenguaje de predicados). El anillo es el de
[`docs/spec/mecanismos/anillos.md`](../spec/mecanismos/anillos.md); `caras` agrupa lo que solo
levanta una cara.

Columnas:

- **Operación**: nombre canónico propuesto, `sustantivo_verbo` en snake_case.
- **Efecto**: `lee`; `escribe` (escribe el store; una operación que lee y escribe es
  `escribe`); `externo` (git, archivos fuera del store, red, procesos).
- **Caras**: los nombres de hoy; `—` es que esa cara no la tiene. Las rutas de `serve` van con
  su método.
- **Marcas**: `dup`, más de un nombre para lo mismo en una cara; `renombre`, las caras usan
  palabras distintas para lo mismo; `hueco: <cara>`, falta en la CLI o en la API (que `serve` y
  `mcp` cubran menos es esperado: `serve` se retira y `mcp` escribe por `changes_apply`);
  `reemplazo → X`, propuesta de que salga y la cubra X; `retirar`, que salga sin reemplazo.

Qué se reutiliza: los `SurfaceDoc` de `knowledge/surfaces/`, que `sldb selfdoc sync` genera
desde el parser, ya listan los comandos de la CLI por grupo. Son una sola cara y por grupo, no
por operación, así que esta tabla los cita como fuente de la columna CLI y no los modifica.
Si JP aprueba la tabla, lo que sigue es que sea datos del store, revisados por reglas, y no
Markdown; queda abierto con qué modelo.

Los verbos que un paquete consumidor registra con `sldb --extension` (ver
[`cli-extension.md`](cli-extension.md)) no son operaciones de sldb y no aparecen en esta
tabla: `test/project/test_command_taxonomy.py` compara la tabla con el parser integrado, construido
sin extensiones, así que esos verbos ni faltan ni sobran aquí.

## Operaciones

### Texto sin store

| Operación | Anillo | Efecto | sldb.api | CLI | serve | mcp | Marcas |
|---|---|---|---|---|---|---|---|
| text_extract | 0a | lee | `extract_payload`, `extract_template_payload` | `extract` | `GET /extract` | — | dup (api: por modelo y por plantilla) |
| text_render | 0a | lee | `render_payload` | `render` | `GET /render` | — | simétrico a `text_extract` |
| text_roundtrip_check | 0a | lee | `validate_document` | `validate` | — | — | renombre (la CLI dice validate y lo que comprueba es la ida y vuelta) |

### Documentos

| Operación | Anillo | Efecto | sldb.api | CLI | serve | mcp | Marcas |
|---|---|---|---|---|---|---|---|
| documents_create | 0b | escribe | `create_document` | `docs create` | `POST /docs`, `POST /docs/create` | — | dup (serve: dos rutas) |
| documents_track | 0b | escribe | `track_document_file` | `docs track` | `POST /docs/track` | — | |
| documents_update | 0b | escribe | `save_document_payload` | `docs update` | `POST /save` | — | renombre (save, update) |
| documents_untrack | 0b | escribe | `untrack_document` | `docs untrack` | `POST /docs/untrack` | — | |
| documents_delete | 0b | escribe | `delete_document` | `docs delete` | — | — | |
| documents_retire | 0b | escribe | `retire_document` | `docs retire` | — | — | borrar con razón; se niega si un campo de otro documento lo nombra |
| hooks_due | 0b | lee | `hooks_due` | — | — | — | los hooks (`__hooks__` del modelo) que disparan los eventos desde un cursor; sldb no los corre |
| documents_read | 0b | lee | `runtime_document`, `extract_document_payload`, `render_document_markdown`, `render_model_with_roundtrip` | `docs show` | `GET /document` | `read_document` | dup (api: formatos de la misma lectura/render) |
| documents_list | 0b | lee | `load_runtime_documents` | `docs list` | — | — | reemplazo → documents_select sin selector |
| documents_select | 0b | lee | `select_documents` | `docs select` | `GET /docs/select` | `select_documents` | |
| documents_exists | 0b | lee | `doc_exists`, `doc_status`, `doc_version`, `tracked_documents` | `docs exists` | — | — | dup (api) |
| documents_replace_text | 0b | escribe | `replace_text` | `docs replace` | — | — | |
| documents_move | 0b | externo | `move_path` | `move` | — | — | |
| documents_ast | 0b | lee | `document_ast`, `split_markdown_nodes` | `ast show` | `GET /ast`, `GET /document/ir` | — | dup (serve); dup (api: el documento rastreado y el texto ya leído) |
| documents_links_resolve | 0b | lee | — | `docs recover` | — | — | reemplazo → edges_read cuando los enlaces del texto entren al índice de aristas (hoy no entran) |
| documents_history | 1 | lee | — | `docs history` | — | — | hueco: api |
| documents_compose | 3 | lee | `compose_document` | `docs compose` | — | — | |
| documents_segments | 3 | lee | `build_document_segments` | — | `GET /document/segments`, `POST /extract/segments` | — | dup (serve); hueco: cli |

### Cambios en lote

| Operación | Anillo | Efecto | sldb.api | CLI | serve | mcp | Marcas |
|---|---|---|---|---|---|---|---|
| changes_propose | 1 | lee | `plan_batch` | — | `POST /changes/propose` | `propose_changes` | hueco: cli |
| changes_apply | 1 | escribe | `apply_batch`, `transaction` | — | `POST /changes/apply` | `apply_changes` | hueco: cli |
| changes_undo | 1 | escribe | `undo_batches` | — | `POST /changes/undo` | `undo_changes` | hueco: cli |

### Valores de un documento

| Operación | Anillo | Efecto | sldb.api | CLI | serve | mcp | Marcas |
|---|---|---|---|---|---|---|---|
| fields_read | 0b | lee | — | `fields show` | `GET /fields` | — | hueco: api (es documents_read con una ruta); `fields show models/…` lee el esquema, que es models_fields_read |
| fields_set | 0b | escribe | — | `fields create`, `fields update` | — | — | dup (dos verbos para escribir un valor); hueco: api (pasa por documents_update) |
| fields_remove | 0b | escribe | — | `fields remove` | — | — | hueco: api |
| fields_list_edit | 0b | escribe | — | `fields append`, `fields clean` | — | — | dup (dos verbos sobre una lista); reemplazo → fields_set con modo |
| fields_query | 0b | lee | — | `fields query` | — | — | reemplazo → documents_select con predicado |

### Secciones

| Operación | Anillo | Efecto | sldb.api | CLI | serve | mcp | Marcas |
|---|---|---|---|---|---|---|---|
| sections_read | 0b | lee | — | `sections show`, `sections fields` | `GET /sections` | — | hueco: api |
| sections_find | 0b | lee | — | `sections find` | — | — | reemplazo → search |

### Navegación y búsqueda

| Operación | Anillo | Efecto | sldb.api | CLI | serve | mcp | Marcas |
|---|---|---|---|---|---|---|---|
| search | 0b | lee | `search`, `where_matches` | `find` | `GET /find` | — | |
| repo_text_search | 3 | lee | — | `explore`, `docs explore` | — | — | dup; reemplazo → search (busca además en docstrings y en los docs del repo, fuera del store) |
| ast_schema | 0b | lee | — | `ast schema` | — | — | hueco: api |

### Modelos

| Operación | Anillo | Efecto | sldb.api | CLI | serve | mcp | Marcas |
|---|---|---|---|---|---|---|---|
| models_create | 0b | externo | `create_model`, `render_model_module` | `models create` | `POST /models/create` | — | escribe el archivo Python del modelo; `render_model_module` lo genera sin escribirlo ni registrarlo, y es lo que usa la CLI |
| models_register | 0b | escribe | `add_model` | `models add` | — | — | renombre (add, register) |
| models_reindex | 0b | escribe | `reindex_model` | `models update` | — | — | renombre (update, reindex) |
| models_remove | 0b | escribe | `remove_model` | `models remove` | — | — | |
| models_list | 0b | lee | `registered_models`, `models_catalog` | `models list` | `GET /models` | `list_models` | dup (api: `models_catalog` da las filas de `GET /models`) |
| models_read | 0b | lee | `describe_model` | `models show` | `GET /models/detail` | `describe_model` | renombre (show, detail, describe) |
| models_check | 1 | lee | `is_model_registered`, `model_contract_changed`, `document_contract_hash` | `models check` | — | — | dup (api: registro, contrato del modelo y contrato de un documento) |
| models_fields_read | 0b | lee | `describe_field`, `describe_model_fields` | — | `GET /schema` | — | hueco: cli (hoy es `fields show models/…`) |
| models_fields_add | 0b | externo | `add_model_field` | `models fields add` | `POST /models/fields-add` | — | escribe el borrador del modelo |
| models_fields_remove | 0b | externo | `remove_model_field` | `models fields remove` | `POST /models/fields-remove` | — | escribe el borrador del modelo |
| models_template_read | 0b | lee | `render_model_template` | `models template show` | — | — | |
| models_template_edit | 0b | externo | `edit_model_template` | `models template edit` | `POST /models/template-edit` | — | escribe el borrador del modelo |
| models_template_anchors | 0b | lee | `template_anchors` | — | — | — | hueco: cli; los textos fijos de la plantilla de un modelo (deskops los quita al leer un documento) |
| models_metadata_edit | 0b | externo | `edit_model_metadata` | `models metadata edit` | `POST /models/metadata-edit` | — | escribe el borrador del modelo |
| models_validate | 1 | lee | `validate_model_draft` | `models validate` | `POST /models/validate` | — | |
| models_promote | 1 | externo | `promote_model_draft` | — | `POST /models/promote` | — | hueco: cli |
| models_inherit | 2 | escribe | `inherit_model` | `models inherit` | — | — | |

### Predicados de enlace

Retirados (2026-12-14, fase 1 del retiro de la superficie vieja): los siete
`predicates_*` salieron de `sldb.api` y de la CLI porque ningún consumidor los
usaba; el vocabulario de enlaces queda en `relation_types_*` y en la declaración
del store. Ver `primitive-catalog-retiro.md`.

### Aristas, nodos y tipos de relación

| Operación | Anillo | Efecto | sldb.api | CLI | serve | mcp | Marcas |
|---|---|---|---|---|---|---|---|
| relation_types_init | 0b | escribe | `init_relations` | `edges init` | — | — | |
| relation_types_list | 0b | lee | — | — | — | `list_relation_types` | hueco: api, cli |
| relation_types_read | 0b | lee | — | — | — | `describe_relation_type` | hueco: api, cli |
| edges_read | 0b | lee | `edges_from`, `edges_to` | `edges show` | `GET /edges` | `neighbors` | renombre (show, neighbors) |
| edges_referrers | 0b | lee | `referrers` | `edges referrers` | `GET /edges/referrers` | — | |
| annotation_create | 0b | escribe | `create_annotation` | — | `POST /annotations` | — | hueco: cli, mcp |
| annotation_list | 0b | lee | `list_annotations` | — | `GET /annotations` | — | hueco: cli, mcp |
| edges_unresolved | 1 | lee | `unresolved_references` | `edges unresolved` | — | — | |
| edges_rewrite | 0b | escribe | `rewrite_references` | `edges rewrite` | `POST /edges/rewrite` | — | |
| edges_canonicalize | 0b | escribe | `canonicalize_relation_ends` | `edges canonicalize` | — | — | AD08: extremos de RelationDoc a la dirección canónica |
| edges_rebuild | 1 | escribe | `rebuild_edges` | `edges rebuild` | — | — | |
| edges_mark_stale | 1 | escribe | `mark_document_stale` | — | — | — | deja el documento stale y sin nodo hasta el rebuild |
| edges_check | 1 | lee | `check_edges` | `edges check` | — | — | |
| nodes_read | 0b | lee | `edge_node` | `graph get` | `GET /edges/node` | — | renombre (graph, edges) |
| nodes_list | 0b | lee | `edge_nodes_of_type` | `graph list` | `GET /edges/nodes` | — | renombre (graph, edges) |
| transitions_evaluate | 1 | lee | `edges_holding`, `edges_blocked`, `apply_effects`, `transition_findings` | — | — | — | hueco: cli |
| transitions_take | 1 | escribe | `take_transition`, `TakenTransition` | `edges take` | — | — | hueco: serve, mcp |
| transitions_history_check | 1 | lee | `state_history_check` | `edges states-check` | — | — | hueco: serve, mcp |

### Análisis del grafo

| Operación | Anillo | Efecto | sldb.api | CLI | serve | mcp | Marcas |
|---|---|---|---|---|---|---|---|
| graph_neighborhood | 3 | lee | — | `graph neighborhood` | `GET /graph/neighborhood` | `neighborhood` | hueco: api |
| graph_path | 3 | lee | — | `graph path` | `GET /graph/path` | — | hueco: api |
| graph_cycles | 3 | lee | — | `graph cycles` | `GET /graph/cycles` | — | hueco: api |
| graph_order | 3 | lee | — | `graph order` | — | — | hueco: api |
| graph_components | 3 | lee | — | `graph components` | `GET /graph/components`, `GET /graph/isolated` | — | hueco: api; dup (serve: lo aislado es parte de components) |
| graph_central | 3 | lee | — | `graph central` | `GET /graph/central` | — | hueco: api |
| graph_similar | 3 | lee | — | `graph similar` | `GET /similar` | — | hueco: api |
| graph_query | 3 | lee | — | `graph query` | — | — | hueco: api; solapa con search: dos lenguajes de consulta |
| graph_sparql | 3 | lee | `graph_sparql` | `graph sparql` | — | — | SPARQL 1.1 de solo lectura sobre la proyección RDF (extra `rdf`) |
| graph_export_rdf | 3 | lee | `graph_export_rdf` | `graph export-rdf` | — | — | serializa la proyección RDF del store (extra `rdf`) |
| graph_snapshot_save | 3 | lee | `load_edge_index`, `save_graph_snapshot`, `graph_snapshot_networkx` | `graph snapshot save` | `GET /graph` | — | renombre (`GET /graph` da documentos y aristas para una interfaz); dup (api: cargar el índice y escribir el snapshot ya obtenido) |
| graph_snapshot_load | 3 | lee | `snapshot_load` | `graph snapshot load` | — | — | lee un snapshot portable ya escrito |
| graph_ingest_semantic_export | 3 | lee | — | `graph ingest-sldb` | — | — | reemplazo → semantic_export con salida node-link |
| corpus_rank | 3 | lee | — | — | `GET /corpus/rank` | — | hueco: api, cli (la API expone el tipo `Corpus`, no la operación) |

### Grafo de proyecto

| Operación | Anillo | Efecto | sldb.api | CLI | serve | mcp | Marcas |
|---|---|---|---|---|---|---|---|
| project_graph_nodes | 3 | lee | `project_graph` | `graph project nodes` | `GET /project-graph/nodes` | — | |
| project_graph_edges | 3 | lee | — | `graph project edges` | `GET /project-graph/edges` | — | hueco: api; solapa con edges_read (otro grafo, la misma pregunta) |
| project_graph_missing | 3 | lee | — | `graph project missing` | `GET /project-graph/missing` | — | hueco: api; reemplazo → edges_unresolved |

### Reglas, anclas y salud

| Operación | Anillo | Efecto | sldb.api | CLI | serve | mcp | Marcas |
|---|---|---|---|---|---|---|---|
| rules_check | 1 | lee | `rules_check` | `rules check` | — | — | |
| rules_explain | 1 | lee | `rules_explain` | `rules explain` | — | — | |
| tags_check | 1 | lee | `tag_check` | `tags check` | — | — | reemplazo → rules_check filtrado por la familia `builtin:tag_namespace:*` |
| links_lint | 1 | lee | — | `lint` | `GET /lint` | — | hueco: api |
| anchors_record | 1 | escribe | — | `anchors record` | `POST /anchors` | — | hueco: api; escribe solo con `--write` |
| anchors_check | 1 | lee | `check_doc_anchors` | `anchors check` | `GET /anchors`, `GET /anchors/coverage` | — | escribe con `--record`; serve lista el estado y la cobertura por fuente |
| anchors_resolve | 1 | lee | `anchors_resolve` | — | — | `anchors_resolve` | hueco: cli |
| anchors_resolve_selection | 1 | lee | `resolve_selection`, `record_anchor_from_selection` | — | `GET /anchors/resolve-selection`, `POST /anchors/resolve-selection` | — | hueco: cli; la cita exacta y la anotación W3C viajan en el bloque y `POST /anchors` por selección escribe el ancla |

### Tags y DAG semántico

| Operación | Anillo | Efecto | sldb.api | CLI | serve | mcp | Marcas |
|---|---|---|---|---|---|---|---|
| tags_parent_add | 0b | escribe | `add_semantic_parent` | `semantic parent add` | — | — | |
| tags_parent_remove | 0b | escribe | `remove_semantic_parent` | `semantic parent remove` | — | — | |
| tags_equivalent_add | 2 | escribe | `add_semantic_equivalence` | `semantic equivalent add`, `stores semantic-map` | — | — | dup (misma forma, dos conceptos; a confirmar que hacen lo mismo); hueco: borrar una equivalencia |
| tags_read | 0b | lee | `semantic_tag` | `semantic show` | — | — | renombre (semantic, tag) |
| tags_namespaces | 0b | lee | `tag_namespaces` | `tags namespaces` | — | — | |
| tags_tree | 0b | lee | `tag_tree` | `tags tree` | — | — | |
| semantic_export | 2 | lee | — | `stores semantic-export` | `GET /semantic-export` | — | hueco: api |

### Store

| Operación | Anillo | Efecto | sldb.api | CLI | serve | mcp | Marcas |
|---|---|---|---|---|---|---|---|
| stores_init | 2 | escribe | `init_store` | `stores init` | — | — | |
| stores_link | 2 | escribe | `link_store` | `stores add` | — | — | renombre (add, link) |
| stores_unlink | 2 | escribe | `unlink_store` | `stores remove` | — | — | renombre (remove, unlink) |
| stores_links_list | 2 | lee | `store_links` | `stores list` | `GET /stores` | — | |
| stores_catalog_find | 2 | lee | `catalog_store` | — | — | — | El store que el catálogo de esta máquina conoce por nombre, o ninguno si no existe o es ambiguo |
| docs_frontmatter_read | 1 | lee | `frontmatter_mapping` | — | — | — | El mapping del frontmatter de un texto, o None; compartido: quien llama no lo modifica |
| docs_frontmatter_strip | 1 | lee | `strip_frontmatter` | — | — | — | El cuerpo de un markdown sin su bloque de frontmatter |
| stores_check | 2 | lee | `check_store` | `stores check` | `GET /stores/check` | `check_integrity` | escribe con `--apply` |
| stores_changes | 2 | lee | `store_changes` | — | — | — | solo lectura: stale y data_mutation sin refrescar ni absorber, y las aristas entrantes de un documento stale; hueco: cli, serve, mcp |
| stores_update | 2 | escribe | `update_store_indexes` | `stores update` | — | — | |
| stores_rebuild_index | 2 | escribe | — | `stores rebuild-index` | — | — | hueco: api; solapa con stores_update (todo contra lo que cambió) |
| stores_fingerprint | 2 | lee | `store_fingerprint` | — | — | — | hueco: cli |
| stores_recent_writes | 2 | lee | `recent_writes` | — | — | — | hueco: cli |
| stores_events | 2 | lee | `events` | — | `GET /events`, `GET /events/stream` | — | stream de eventos de escritura con cursor (write-event-stream.md, fases 1 a 3); hueco: cli, mcp |
| stores_require_hash | 2 | lee | `require_store_hash` | — | — | — | hueco: cli |
| stores_declare | 2 | lee | — | `stores declare` | — | — | hueco: api |
| stores_build | 2 | escribe | `build_store` | `stores build` | — | — | |
| stores_scaffold | 2 | externo | `scaffold_store` | `stores scaffold` | — | — | |
| stores_prune_missing | 2 | escribe | `prune_missing_includes` | `stores prune-missing` | — | — | saca de los include.paths de .sldb/store.yaml las rutas cuyo archivo ya no existe (y una regla que queda vacía); sin --apply solo reporta |
| stores_install_package | 2 | escribe | `install_package` | `stores install-package` | — | — | instala lo que un paquete declara (entry point sldb.plugins); ver packages.md |
| stores_reconcile | 2 | externo | — | `stores reconcile` | — | — | hueco: api; escribe el catálogo global |
| stores_merge_driver | 2 | externo | `install_merge_driver` | `stores merge-driver` | — | — | lo llama git; la API solo lo instala |
| plugins_interface_lint | 1 | lee | `lint_plugin_interface` | `plugins lint` | — | — | linteo por AST de la interfaz de un plugin (plugins.md §6), sin importarlo |
| stores_init_hook_check | 2 | lee | — | `stores init-hook-check` | — | — | hueco: api; lo llama el hook pre-commit que instala `stores init` (oculto en la ayuda) |
| stores_exists | 2 | lee | `store_exists` | — | — | — | si la ruta es un store declarado, sin exigir el índice construido |
| stores_unprepare | 2 | escribe | `unprepare_store` | — | — | — | borra el índice derivado; el store sigue existiendo, sin preparar |
| stores_index_generation | 2 | escribe | `index_generation` | — | — | — | la generación del índice SQLite del store, preparándolo si falta |
| stores_derived_save | 2 | escribe | `save_derived` | — | — | — | guarda un payload derivado con nombre en el índice SQLite del store, sellado con su generación |
| stores_derived_load | 2 | lee | `load_derived` | — | — | — | el derivado con nombre si su generación sigue vigente; `None` si cambió o no existe |
| resident_forward | caras | externo | `forward_to_resident` | — | — | — | el cliente del residente de un store, para una cara que no es la CLI de sldb; None cuando el comando debe correr en proceso |

### Notaciones y vistas

Hay dos clases de vista con el mismo nombre: las compuestas (`views`) y las de proyección
(`notations`, `/views/projection`). El MCP ya las sirve juntas con `list_views` y
`resolve_view`; la propuesta es que las demás caras hagan lo mismo.

| Operación | Anillo | Efecto | sldb.api | CLI | serve | mcp | Marcas |
|---|---|---|---|---|---|---|---|
| notations_list | 3 | lee | — | `notations list` | `GET /notations` | — | hueco: api; la CLI lista también vistas de proyección |
| notations_sync | 3 | escribe | `sync_notation`, `sync_palette` | `notations sync` | — | — | |
| notations_validate | 3 | lee | — | `notations validate` | — | — | hueco: api |
| notations_from_graph | 3 | lee | — | `notations from-graph` | — | — | hueco: api |
| notations_resolve_documents | 3 | lee | `resolve_documents` | `notations resolve` | `POST /notations/resolve` | — | |
| views_list | 3 | lee | `list_views`, `list_projection_views` | `views list` | `GET /views`, `GET /views/projection` | `list_views` | dup (dos clases de vista) |
| views_resolve | 3 | lee | `run_view`, `evaluate_projection_view`, `resolve_view` | `views run`, `notations view` | `GET /views/{name}`, `GET /views/projection/evaluate`, `POST /views/projection/evaluate`, `GET /notations/view` | `resolve_view` | dup (tres clases de vista); renombre (run, evaluate, view, resolve) |
| views_save | 3 | escribe | `save_projection_view` | — | `POST /views/projection/save` | — | hueco: cli |
| views_export_static_site | 3 | externo | `export_static_site` | — | — | — | hueco: cli, serve, mcp; escribe el sitio fuera del store sin modificarlo |

### Documentación generada del código

| Operación | Anillo | Efecto | sldb.api | CLI | serve | mcp | Marcas |
|---|---|---|---|---|---|---|---|
| selfdoc_scan | 3 | lee | — | `selfdoc scan`, `selfdoc python-scan` | — | — | dup (dos fuentes, un verbo: propuesta, una opción de fuente) |
| selfdoc_sync | 3 | escribe | — | `selfdoc sync`, `selfdoc python-sync` | — | — | dup (ídem) |
| selfdoc_check | 3 | lee | — | `selfdoc check`, `selfdoc python-check` | — | — | dup (ídem) |

## Sin operación

| Nombres | Cara | Motivo |
|---|---|---|
| `help`, `faq` | cli | ayuda |
| `init`, `example` | cli | arranque: escriben un archivo de skill o el ejemplo, no tocan un store |
| `serve`, `mcp`, `primitives-mcp` | cli | levantan una cara (el servidor de primitivas por FastMCP con code mode) |
| `GET /api-doc` | serve | las rutas de edges, views, changes y events como `hydra:ApiDocumentation`, generado desde las tablas de rutas |
| `GET /health` | serve | estado del servidor |
| `list_signals` | mcp | los avisos de cambio que recibió el servidor MCP: son de la cara |
| `field_id`, `anchor_node_id`, `as_node_id`, `bare`, `doc_node_id`, `field_node_id`, `file_node_id`, `kind`, `model_node_id`, `relation_type_node_id`, `section_node_id`, `tag_node_id` | api | construir o partir identificadores de nodo; desde AD04 cada id es la dirección canónica del nodo y `as_node_id` reescribe un id `sldb://` viejo |
| `parse_data_value`, `deep_get`, `deep_set`, `deep_delete`, `ensure_list`, `leaf_paths` | api | leer un valor escrito como texto y recorrer rutas de un payload en memoria |
| `anchors_covering`, `anchor_status`, `payload_tags`, `tag_reach`, `parse_code_ref`, `parse_anchor_ref` | api | anclajes para quien ya leyó los archivos: cobertura desde el índice (con la fuente de cada ancla), estado desde el payload y el texto ya leído, tags y su alcance, y la forma de una referencia de código o de texto |
| `serialize_document`, `serialize_edge_node_records`, `serialize_edge_records` | api | serializar para una cara |
| `get_store_context`, `registered_model`, `open_store`, `read_store`, `load_registered_model`, `resolve_model_ref`, `locate_model_source`, `resolve_indexed_document`, `indexed_model_bases`, `refuse_unknown_family`, `tag_folder`, `federated_stores`, `has_rules`, `indexed_entries`, `indexed_payload`, `indexed_payloads`, `stale_checked_once`, `model_semantic_tags`, `store_project_root`, `linked_rules`, `rule_graph`, `resolve_subject`, `payload_findings`, `declared_files`, `indexed_documents` | api | resolución interna que usan las operaciones |
| `execute_query`, `query_snapshot`, `snapshot_save` | api | consultar el grafo de conocimiento con una consulta estructurada y guardar su instantánea |
| `sync_spec`, `extract_sections`, `resolve_runtime_doc` | api | sincronizar un SpecDoc con su vista, partir un documento en secciones y resolver un documento de runtime |
| `record_anchor`, `write_anchor` | api | registrar y escribir un ancla ya resuelta |
| `check_palette`, `wcag_contrast`, `load_notation`, `load_palette`, `notation_palette`, `resolve_color`, `resolve_style`, `catalog_entries`, `component_spec_from_graph`, `load_spec`, `validate_spec`, `projection_node_id`, `sync_catalog`, `notation_payload`, `palette_payload`, `relation_type_payload`, `glyph_payload`, `link_payload`, `resolve_catalog_path`, `find_spec_store`, `discover_packages`, `normalize_plugin`, `graph_path`, `check_anchors` | api | notaciones, paletas, specs y catálogo de diagramas que specIR declara: cargar, validar, sincronizar, resolver estilo y color, payloads de notación, paleta, glifo y vínculo; descubrir paquetes; camino en el grafo; chequear anclas |
| `NOTATION_SHAPES`, `NOTATION_MODEL_REFS`, `NOTATIONS_DIR`, `PALETTES_DIR`, `RELATION_TYPES_DIR` | api | constantes de notación: formas, referencias de modelo y carpetas del store donde se sincronizan notaciones, paletas y tipos de relación |
| `code_runtime_available` | api | si el runtime de tree-sitter para la gramática de una ruta está instalado (el extra `code`); sin él, los facts de código no corren |
| `load_store_declaration`, `save_store_declaration` | api | leer y escribir la declaración de un store (`store.yaml`) como `StoreDeclaration`; mientras la declaración no pase a SQLite |
| `parse_address`, `format_address`, `normalize_address`, `Address`, `AddressError` | api | leer, imprimir en forma canónica y normalizar una dirección de la gramática de `docs/addressability_model.md` (AD02) o un export id `Modelo:nombre`; desde AD09 una escritura vieja (`sldb://`, `st.{}`, `se.`, `docs/<Modelo>/`) es un `AddressError` que nombra la forma canónica |
| `resolve_address`, `AddressNotFound` | api | llevar cualquier dirección de la gramática (o una escritura vieja) a lo que nombra: el store, un modelo, el esquema de un campo del modelo, un documento, un valor, una sección con su rango de líneas, o la lista de direcciones de una familia, un comodín o un significado (AD03); los resolvedores viejos siguen hasta AD07/AD08 |
| `forget_process_caches` | api | vaciar las cachés de proceso registradas (todas, o las de un store) y correr las invalidaciones propias de documents_hash, el índice, los shards y el runtime: lo que se llama tras escribir el store por fuera de la api |
| `code_facts`, `undeclared_frontmatter_keys`, `find_structural_noise` | api | análisis de archivos o de un texto ya leído: facts de código bajo una raíz, claves del frontmatter no declaradas por el modelo y ruido estructural de un documento |
| `document_edges`, `memoized_project_graph`, `is_record_text` | api | piezas del grafo de proyecto: las aristas entre documentos de un store, el grafo de proyecto memoizado y si un texto tiene forma de registro |
| `Segment` | api | alias de tipo |
| `Corpus`, `CorpusEntry`, `FieldEntry`, `FieldHit`, `FieldProjection`, `Hit`, `IndexProjection`, `CompositionPiece`, `CompositionSpec`, `DocumentSegments`, `FieldSegment`, `LiteralSegment`, `SourceRef`, `DocumentHashes`, `DocumentReference`, `DraftDocumentCheck`, `DraftValidationReport`, `EdgeCheckReport`, `EdgeIndex`, `EdgeNodeRecord`, `EdgeRebuildReport`, `EdgeRecord`, `FieldDecl`, `FieldDescription`, `LinkedStore`, `ModelCheck`, `ModelDeclaration`, `ModelDescription`, `ModelDocumentSummary`, `ModelDraft`, `ModelFieldSummary`, `ModelRegistration`, `ModelSource`, `RegisteredModel`, `RelationsInitReport`, `StoreFingerprint`, `StoreLocation`, `StoreUpdateReport`, `RuntimeDocuments`, `InvalidDocument`, `UnresolvedModel`, `AmbiguousSelectionError`, `Selector`, `DocRefStatus`, `AmbiguousDocument`, `WherePredicateError`, `StructuredNLDoc`, `UnresolvedReference`, `BatchReport`, `ConflictError`, `EdgeRejection`, `SLDBStoreError`, `SLDBStoreNotFoundError`, `SLDBStoreNotPreparedError`, `SLDBValidationError`, `SLDBError`, `SLDBDocumentTargetError`, `SLDBModelError`, `SLDBRuleViolationError`, `RelationDoc`, `RelationTypeDoc`, `RollbackError`, `Transaction`, `NothingToUndo`, `UndoReport`, `MovePathReport`, `ScaffoldReport`, `Seed`, `StoreDeclaration`, `PackageDeclaration`, `PackageModel`, `PackageInstallReport`, `ProjectGraph`, `ProjectGraphConfig`, `Referrer`, `RewriteReport`, `RetireReport`, `CanonicalEndsReport`, `EndChange`, `GlyphDoc`, `LinkDoc`, `NotationDoc`, `PaletteDoc`, `SpecDoc`, `SpecNodeDoc`, `ViewDoc`, `TagNamespace`, `DeclaredStore`, `SubscriptionDoc`, `StaticSitePage`, `StaticSiteReport`, `MissingProjectTarget`, `GraphSnapshot`, `DocumentNode`, `FileNode`, `ProjectGraphExtraction`, `Edge`, `KnowledgeNode`, `RelationFilter`, `StructuredQuery`, `SystemIdentity`, `ViewError`, `ActivityDiagram`, `AnyDiagram`, `BaseDiagram`, `ClassDiagram`, `ComponentDiagram`, `DeploymentDiagram`, `DiagramStoreEnvelope`, `EnforcementArtifact`, `EnforcementFact`, `MatrixDiagram`, `ReflectionDiagram`, `SequenceDiagram`, `StateDiagram`, `DiagramType`, `AmbiguousPathError`, `InvalidColorError`, `NotationError`, `UnknownIconError`, `UnknownKindError`, `UnknownNotationError`, `UnknownReferenceError`, `UnknownShapeError`, `NotationValidationError`, `NotationSpec`, `PaletteSpec`, `GraphFilter`, `SpecHeader`, `SpecSync` | api | tipos de dato, reportes y excepciones de las operaciones |

## Lo que la tabla deja ver

Nota del 2026-11-30: ya salieron los alias ocultos en singular, `journal`, `inbox` y `bench`
(este pasó a `tools/sldb_bench/`), y 13 nombres de `sldb.api.__all__` sin usuarios fuera de la API
([`borrar-y-unificar.md`](../spec/mecanismos/borrar-y-unificar.md)). Las cifras de abajo son las
del 2026-11-27.


- **La CLI pasa de 151 comandos hoja a unos 120 sin perder nada**: salen los 17 alias ocultos,
  el grupo `legacy`, `journal`, las dos migraciones si ya no hacen falta, `inbox` y `bench`.
  Con los reemplazos propuestos (búsquedas, predicados, vistas, `fields`) quedan unos 100.
- **La navegación tiene más de diez entradas** (`find`, `explore`, `fields query`,
  `sections find`, `graph query`, `legacy`, `docs select`, …). El eje 4 de JP pide una.
- **El anillo 1 no tiene verbo propio**: revisar está repartido entre `stores check`,
  `edges check`, `rules check`, `tags check`, `models check`, `anchors check`, `lint` y
  `docs recover`.
- **El análisis del grafo no está en la API**: la CLI y `serve` lo calculan cada una por su
  lado.
- **Escribir en lote solo existe en el MCP** (`propose_changes`, `apply_changes`,
  `undo_changes`); la CLI no puede proponer, aplicar un lote ni deshacer.
- **Faltan celdas del eje 1**: borrar un store, cambiar un campo de modelo, crear o borrar una
  sección o un tag, borrar una equivalencia semántica.

## Abierto

- Que JP apruebe los nombres canónicos y las marcas de reemplazo.
- Con qué modelo del store queda la tabla cuando se apruebe.
- La gramática de direcciones (ADR [One Address Grammar](one-address-grammar-two-spaces.md),
  borrador): cambia los argumentos de casi todas las filas, no las filas.

## Puerta pública del MCP: `sldb.api.mcp`

Extender el servidor MCP es parte de la cara `mcp`, no una operación: quien escribe una
extensión (`--extension module:function`, o una pasada a `build_server(..., extensions=)`)
importa todo desde `sldb.api.mcp` en vez de módulos internos de `sldb.mcp`. El submódulo
reexporta, sin moverlos de donde viven: `serve` y `build_server` (con `extensions=`), el
contrato de la extensión (`Extension`, `BatchValidator`, `load_extension`, `discover_extensions`, `ServerContext`,
`SignalServer`), los niveles de mutabilidad (`READ`, `CONTENT`, `RULES`, `LEVELS`,
`LevelError`, `server_level`, `model_level`, `require`), las anotaciones de herramienta
(`READ_ONLY`, `PROPOSES`, `WRITES`), el paginado (`DEFAULT_LIMIT`, `MAX_LIMIT`, `page`,
`check_window`) y los cambios tipados (`AssertEdge`, `BatchChange`, `Change`,
`CreateDocument`, `DeleteDocument`, `Proposal`, `RetractEdge`, `UpdateDocument`). Para
decir una regla propia en la descripción de una herramienta ya registrada (por ejemplo
`propose_changes`) está `extend_tool_description(server, name, extra)`, que devuelve
`False` si el nivel no registró esa herramienta; no hace falta tocar el tool manager del
servidor. Estos nombres no están en `sldb.api.__all__`: el servidor MCP pide el extra
opcional `mcp`, así que el submódulo los importa al primer uso y `sldb.api` sigue siendo
usable sin él; por eso tampoco son filas de las tablas de arriba.
Test: `test/bases/sldb/mcp/test_api_mcp.py`.
