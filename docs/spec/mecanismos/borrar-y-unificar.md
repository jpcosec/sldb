# Qué borrar y qué unificar en sldb

Clase de página: inventario. Fecha: 2026-11-30. Es la etapa 3 del refactor (borrar lo que nadie
usa, unificar duplicados). **No se borró nada**: cada fila es un candidato con su evidencia, para
ejecutarlo dentro del refactor a módulos. Criterio de JP: sin retrocompatibilidad, y que alguien
use un comando no es razón para dejarlo.

## Cómo se armó

- **Sin usuarios**: un índice de src/sldb (layout anterior a Polylith; imports resueltos con `ast`, también los relativos, y
  toda mención de un módulo de sldb con puntos, como texto, para los imports dinámicos) contra cuatro corpus: el resto
  de src/sldb, `tools/` y `contracts/`, los tests, y los consumidores (`deskops`, `IR`,
  `UIs/graph_ui`, `UIs/marcado`). "Sin usuarios" es cero en todos salvo, a lo sumo, los tests,
  que se reescriben al cerrar el refactor.
- **Duplicados**: las marcas `dup`, `reemplazo` y `retirar` de
  [`command-taxonomy.md`](../../architecture/command-taxonomy.md), más los módulos que se declaran
  a sí mismos "Compatibility bridge" o "re-exported for existing importers".
- **La cara hace la operación**: los archivos de `cli/` que escriben el store por su cuenta
  (importan `save_*`, `cascade_store_hash`, `stamp_model_node`, `rebuild_*` o `store_lock`).
- Límite: el índice compara identificadores, así que un nombre genérico puede tener usuarios que
  no lo son. Por eso cada fila trae su evidencia y no se infiere nada sin mirarla.

Riesgo: **bajo**, nada fuera del archivo cambia; **medio**, hay que apuntar importadores de sldb
a otro módulo; **alto**, un consumidor se rompe y hay que avisarle por su inbox antes.

## 1. Borrar: módulos sin usuarios

| Candidato | Por qué | Evidencia | Riesgo |
|---|---|---|---|
| `cli/commands/find_filters.py` | puente de compatibilidad sin importadores (`FindFilters` es el nombre viejo de `RecordFilters`) | 0 usuarios en src, tools, tests y consumidores | bajo |
| `cli/commands/find_utils.py` | puente a `api.records.RuntimeDocProxy` sin importadores | ídem | bajo |
| `cli/search_record.py` | puente a `api.records.SearchRecord` sin importadores | ídem | bajo |
| `cli/section_record_cls.py` | puente a `api.records.SectionRecord` sin importadores | ídem | bajo |
| `selfdoc/click_scanner.py` (90 líneas) | escanea CLIs hechas con click; la de sldb es argparse y ningún consumidor lo usa | 0 usuarios en todos los corpus | bajo |
| `selfdoc/citations.py` | lee citas `spec NN` de docstrings "para un consumidor"; ninguno lo usa | 0 usuarios en todos los corpus | bajo |
| `store/query_engine/where_subject.py` | reemplazado por `store/graph/language/predicate_documents.payload_holds`, que ya rellena `{campo}` desde el sujeto; `fill_braces` no lo llama nadie | 0 usuarios; `edge_effects.py` y `view_rows.py` lo nombran solo en docstrings | bajo |
| `api/documents/payload_diff.py` | su docstring dice que lo usa `save_document_payload`, pero no lo usa nadie | 1 test (`test/components/sldb/stores/schema/test_model_lifecycle.py`), 0 en src | bajo |
| `store/query_engine/rules.py` | fachada "para los tests del spec", sin lógica propia | solo `test/project/test_rules_language_spec.py`; los tests nuevos importan `store.graph.language` directo | bajo |
| `examples/pandoc_cv/` | ejemplo que ningún comando empaqueta (`sldb example` usa `reference_bundle`) | 0 usuarios en código; lo nombran `docs/faq.md:113` y `docs/architecture_map.md` (foto histórica) | bajo |
| `selfdoc/source_graph_file.py::graph_is_current` | función sin usuarios | 1 test | bajo |
| símbolos sueltos sin ninguna mención fuera ni dentro de su archivo: `api/model_drafts/backfill.py::missing_fields`, `api/model_drafts/field_blocks.py::field_block_source`, `api/schema/describe_field.py::schema_snapshot`, `cli/serve/schema.py::schema_models`, `core/renderer_engine/payload_call.py::accepts_recorder`, `store/edge_index/validation.py::validate_edge_index`, `store/source_guard.py::target_write`, `api/documents/payload_diff.py::field_label` | funciones públicas que nadie llama | índice de identificadores: 0 en todos los corpus | bajo |

## 2. Borrar: puentes de compatibilidad con importadores

Estado (2026-11-30): hecho. Los de riesgo medio salieron en 952054938; `cli/store_context.py`,
`cli/model_utils.py`, `parse_data_value` en `cli/utils.py` y el reexport de `serialize_document`
en `cli/serve/routes.py` salieron cuando deskops (fa26a693b) y graph_ui (ec47ca0) importaron de
`sldb.api`. `catalog_payload`, `run_draft_op` y `run_report_op` siguen como piezas del servidor.

Unificar es apuntar cada importador al módulo real y borrar el puente.

| Puente | Módulo real | Importadores | Riesgo |
|---|---|---|---|
| `cli/store_context.py` | `api/stores/store_discovery.py` | 28 archivos de src, 3 tests; **deskops**: deskops/identity.py, deskops/domain_tree.py, deskops/services/tasks.py y deskops/cli/commands/repo.py (`get_store_context`) | alto |
| `cli/model_utils.py` | `api/model_registry/model_reference.py` | 22 de src, 10 tests; **deskops**: deskops/cli/commands/message.py y dos tests (test_desk_sync, test_task_lifecycle_validator); **graph_ui**: frontends/mindmap/sldb_adapter.py y su test test_mindmap_compiler (`resolve_model_ref`, `registered_model`) | alto |
| `cli/graph_ops/__init__.py` | `api/records` | 12 de src, 2 tests | medio |
| `cli/commands/models_utils.py` | `api/model_drafts` | 5 de src, 1 test | medio |
| `cli/dict_utils.py` | `api/documents` (rutas de payload) | 4 de src | medio |
| `cli/commands/models_validate_utils.py` | `api/model_drafts` | 3 de src | medio |
| `cli/commands/store_update.py` (reexporta) | `api/stores` | 3 de src, 5 tests | medio |
| `cli/commands/doc_lookup.py` | `api/documents/document_lookup.py` | 2 de src | medio |
| reexports sueltos: `store/runtime_cache.py` (`documents_hash`), `api/stores/link_store.py` (`expand_link_path`, `kept_as_written`), `cli/serve/routes.py` (`serialize_document`, `graph_documents`) | sus módulos de origen | `store/runtime_cache.py` lo importan 19 tests; `cli/serve/routes.py`, 1 consumidor | medio |

Los consumidores también importan otras piezas internas de la CLI que no son puentes:
`sldb.cli.serve.models_route_support` (`run_draft_op`, `run_report_op`, 5 usos),
`sldb.cli.serve.save_routes.save_request` y `sldb.cli.utils.parse_data_value`. Lo que un
consumidor necesita va en `sldb.api`, no en la CLI.

## 3. Borrar: comandos y su código

| Candidato | Por qué | Evidencia | Riesgo |
|---|---|---|---|
| grupo `legacy` y sus 6 alias ocultos de raíz (`ls`, `get`, `glob`, `raw-find`, `recover`, `compose`): `cli/commands/legacy.py`, `cli/parsers/legacy.py`, `cli/commands/query.py` (67 líneas, solo lo usa `legacy`), `CLI._alias_to_legacy` en `cli/dispatcher.py`, `LEGACY_HELP` en `help_texts_other2.py` y las menciones en `help_texts_core.py`, `help_texts_short.py`, `help_texts_find.py` y `cli/parsers/misc.py` | duplica `fields show`, `docs show`, `docs select`, `find`, `docs recover` y `docs compose` | taxonomía: fila `addresses_read` (retirar) y las filas `search`, `documents_links_resolve` y `documents_compose` (dup); su propia ayuda dice que los alias son "deprecated spellings" | medio (la gramática `st.{Model}.doc.field` solo existe aquí; la reemplaza la de la ADR de direcciones) |
| alias ocultos en singular (`store`, `model`, `doc`): `cli/parsers/hidden.py`, `cli/singular_handlers.py` | duplican `stores`, `models` y `docs` | taxonomía: dup en `stores_init`, `stores_link`, `stores_check`, `stores_update`, `tags_equivalent_add`, `models_register`, `models_reindex` y `documents_create/track/update/untrack` | bajo |
| `journal show`, `journal verify`, `api.journal`, `api.verify_journal`: `cli/commands/journal.py`, `cli/parsers/journal.py`, dos funciones de `api/journal.py` | retirados el 2026-11-04; solo imprimen el aviso | taxonomía: "Sin operación". El paquete `store/journal/` (sus tipos) se va con ellos; lo que usan `apply_batch`, `undo_batches` y `mcp/write/undo.py` para deshacer es otro módulo, `store/write_journal.py`, que se queda | bajo |
| `stores migrate-hashes` y `stores migrate-layout`: `cli/commands/store_migrate_*.py`, `api/stores/migrate_hash_names.py`, `api/stores/migrate_layout.py`, `store/migration_legacy_layout.py`, `store_is_prepared`, y las rutas `legacy_*_path` de `store/layout.py` que lee `store/io/store_index.py` | migraciones de una vez; sin retrocompatibilidad, un store viejo se reconstruye | taxonomía: retirar en `stores_migrate_hashes` y `stores_migrate_layout` | medio (antes, comprobar que ningún store de los consumidores siga en el layout viejo) |
| el comando inbox (6 archivos `cli/commands/inbox*.py`, 278 líneas) | escribe en `desk/inbox/`, que es de deskops (`deskops message send`) | taxonomía: "Sin operación", retirar | bajo |
| el comando bench (cli/bench/, 10 archivos, 406 líneas; `cli/commands/bench.py`, `cli/parsers/bench.py`) | mide sldb y deskops; es herramienta de desarrollo, no operación | taxonomía: "Sin operación", va a `tools/` | bajo |
| `api.apply_batches`, `api.move_document`, `api.effects_of`, `api.split_doc_ref`, `api.split_field_id`, `api.tag_evaluations`, `api.template_anchors`, `api.on_check_findings`, `api.rules_on_check`, `api.reindex_model` (ver 4) | nombres de `sldb.api.__all__` que nadie usa fuera de `sldb/api` (ni la CLI, ni el MCP, ni los consumidores) | índice: 0 fuera de `sldb/api`; algunos los usan tests | bajo: salen de `__all__`, el código sigue si lo usa otra función de la API |

## 4. Unificar: la cara hace la operación

La regla de los anillos es que las caras no agregan operaciones. Estos archivos de la CLI
escriben el store por su cuenta en vez de llamar a la API.

| Candidato | Duplica | Evidencia | Riesgo |
|---|---|---|---|
| `cli/commands/model.py::update` y `_rehash_and_save` (`models update`) | `api.reindex_model`, que nadie llama | `model.py` importa `rehash_documents`, `cascade_store_hash`, `stamp_model_node`, `rebuild_derived_indexes`; `reindex_model` tiene 0 usuarios fuera de la API | medio |
| `cli/commands/model_add.py`, `cli/commands/model.py::add` (`models add`) | `api.add_model` (la CLI la llama y además escribe índices a mano) | importa `save_models_index`, `store_lock`, `write_new_model_indexes` | medio |
| `cli/commands/doc.py::update` y `_write_and_rehash` (`docs update`) | `api.save_document_payload`, que usa `POST /save` | importa `save_document_shard`, `cascade_store_hash`, `stamp_model_node`, `rebuild_derived_indexes` | medio |
| `cli/commands/store_semantic_map.py` (`stores semantic-map`) | `api.add_semantic_equivalence` (`semantic equivalent add`) | escribe el DAG con `save_semantic_dag`, en los dos sentidos | bajo |
| `cli/commands/predicates.py`, `predicates_file.py` | no hay operación en la API; la CLI es la única implementación | importan `load_store_index`/`save_store_index` | medio (sale con la unificación de los tres vocabularios de enlace: taxonomía, sección de predicados) |
| `cli/selfdoc_write.py` | no hay operación en la API | escribe por `save_*` | medio |

## 5. Unificar: duplicados que marca la taxonomía

| Candidato | Unificar en | Evidencia |
|---|---|---|
| `find`, `explore`, `docs explore`, `sections find`, `fields query`, `graph query` | una navegación (`search`) | filas `search`, `repo_text_search`, `sections_find`, `fields_query`, `graph_query` |
| `views list`, `views run`, `notations view`, `notations list` (en lo que lista vistas) y las rutas `/views`, `/views/projection*` y `/notations/view` | `views_list` y `views_resolve` sobre las tres clases de vista, como ya hace el MCP (`mcp/read/views.py`) | filas `views_list` y `views_resolve` |
| `graph project missing` y `edges unresolved`; `graph project edges` y `edges show` | una lectura de aristas y una de referencias sin destino | filas `project_graph_missing` y `project_graph_edges` |
| `tags check` | `rules check` filtrado por la familia `builtin:tag_namespace:*` | fila `tags_check` |
| `fields create` y `fields update`; `fields append` y `fields clean` | una escritura de valor (con modo para listas) | filas `fields_set` y `fields_list_edit` |
| `selfdoc scan/sync/check` y sus tres `python-*` | tres comandos con una opción de fuente | filas `selfdoc_*` |
| rutas `POST /docs` y `POST /docs/create`; `GET /ast` y `GET /document/ir`; `GET /graph/isolated` (parte de components) | una ruta cada una (o nada, si `serve` se retira según la ADR de fastmcp) | filas `documents_create`, `documents_ast`, `graph_components` |
| `api.runtime_document`, `api.extract_document_payload`, `api.render_document_markdown` | una lectura con formato | fila `documents_read` |
| `api.doc_exists`, `api.doc_status`, `api.tracked_documents` | una | fila `documents_exists` |
| relleno de `{campo}`: `api/views/view_rows.py` (`PLACEHOLDER`) y el de `payload_holds` | uno | dos implementaciones del mismo relleno de llaves desde un sujeto |

## 6. Contenido de un repo dentro del producto

| Candidato | Por qué | Evidencia | Riesgo |
|---|---|---|---|
| `cli/commands/lint.py`: `LEGACY_PREFIXES` (`Lab_Chile-Teva/`, `otros_proyectos/`, …) y `ALLOWED_PREFIXES` | rutas de un proyecto concreto metidas en el producto genérico (`contracts/identity.toml`) | líneas 13-14 | bajo: pasan a configuración del store o se borran |

## 7. Las tres funciones sobre el techo de tamaño

Las tres tienen cuerpos de 5 a 10 líneas; lo que las pasa de 40 son la firma y el docstring.
No hay lógica que partir: hay parámetros que agrupar.

| Función | Hoy | Cómo partirla |
|---|---|---|
| `api/documents/apply_batch.py::apply_batch` (43) | un parámetro `dry_run` cambia lo que devuelve (`planned`, `rejections`) y el docstring explica los dos modos | separar `plan_batch(store, changes, pythonpath)` (la vista previa: `changes_propose` en la taxonomía) de `apply_batch` (aplicar); cada una documenta un solo resultado. El detalle de los guardas (`expected_*`) pasa al docstring del módulo |
| `api/model_create/create_model.py::create_model` (43) | 14 parámetros, uno (`actor`) "aceptado por compatibilidad, ya no se registra" | borrar `actor`; reunir `fields`, `template`, `base`, `containment`, `references`, `compositions`, `semantics` y `authority` en un modelo `ModelDeclaration` (pydantic), que es el payload JSON de un modelo; la firma queda `create_model(store, declaration, target_package, pythonpath)` |
| `api/notations/component_spec_graph.py::component_spec_from_graph` (49) | 17 parámetros: filtros de nodos y aristas, alcance por módulo y campos de presentación | reunir `node_types`, `models`, `relations`, `exclude_relations`, `drop_isolated` y `module_prefixes` en un `GraphFilter`; `payloads`, `label_field`, `kind_field` y `group_field` ya tienen su `_Fields` interno, que pasa a ser parámetro; `spec_id`, `title` y `source` en un `SpecHeader` |

Abierto, de JP: si la puerta de tamaño debe contar el docstring. Con el docstring adentro, una
función bien documentada choca con el techo antes que una que no lo está.

## Orden sugerido

1. Lo de riesgo bajo de las secciones 1, 3 y 6, en un solo paso: no cambia nada que otro use.
2. Los puentes de riesgo medio de la sección 2, apuntando los importadores de sldb.
3. La sección 4, cada una con un test de uso completo de la CLI que muestre que sigue igual.
4. Los puentes que rompen consumidores (`cli/store_context.py`, `cli/model_utils.py` y las
   piezas de `cli/serve` que importan): primero una nota al inbox de deskops y de graph_ui con
   el reemplazo, después se borran.
5. La sección 5 depende del rediseño de comandos
   ([`metodologia-rediseno-de-comandos.md`](metodologia-rediseno-de-comandos.md)); no antes.
