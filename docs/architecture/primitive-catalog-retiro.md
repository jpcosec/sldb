# Retiro de la superficie vieja: inventario de consumidores (fases 1 y 2)

Fecha: 2026-12-14. Acompaña a `primitive-catalog.md` §4 («Lo que muere») y a la
tarea `task-se-borra-la-superficie-vieja-de-sldb-y-cada-consumidor-usa-las-primitivas`
(fase 1: solo se borra en sldb lo que ningún consumidor usa; los consumidores no
se tocan en esa vuelta, quedan las notas de reemplazo al final. Fase 2: se borra
`stores migrate-layout` y `sldb.api.store_is_prepared`, que en la fase 1 quedaban
vivos porque deskops y los tests de graph_ui los usaban y ya no: deskops
8133c4415 y graph_ui fc1d618; comprobado con git grep en deskops, specir,
graph_ui y marcado, sin más menciones que un snapshot histórico de deskops).

Método: grep en código y tests (archivos versionados) de deskops, specir,
graph_ui y marcado, buscando cada nombre de API, cada comando CLI y cada alias.
Quedan fuera, por no ser código ni tests: `runs/`, `.sldb_cache/`, `.worktrees/`
y el contenido del drawer de cada consumidor. Las citas son `archivo:línea`
relativas a la raíz de cada repo consumidor.

## Tabla: lo marcado «muere», quién lo usa y por qué se reemplaza

| Comando / ruta | Consumidores que lo usan (código y tests) | Reemplazo | ¿Se borró en esta vuelta? |
|---|---|---|---|
| `addresses_read`: `legacy ls`, `legacy get`, `legacy glob` y alias `ls`, `get`, `glob` | Ninguno (deskops, specir, graph_ui, marcado: 0 aciertos en código/tests) | `docs show` / `fields show` (leer campo por dirección pública), `find` y `docs select` para listar/filtrar; primitiva `documents_read` con `parts` y `navigate` | Sí: grupo `legacy` y alias fuera de la CLI |
| `legacy find` y alias `raw-find` (alias de `search`) | Ninguno | `find` (superficie pública, sigue viva); primitiva `search_text` | Sí, solo el alias `legacy find`/`raw-find`; `find` queda |
| `legacy recover` y alias `recover` | Ninguno | `docs recover` (sigue viva) | Sí, solo el alias |
| `legacy compose` y alias `compose` | Ninguno | `docs compose` (sigue viva) | Sí, solo el alias |
| `predicates_create`: `sldb.api.add_predicate`, `predicates add` | Ninguno | Declarar el predicado en `predicates:` de `.sldb/store.yaml` y reconstruir (`stores build` lo aplica al índice); vocabulario único en `models_declare` (`kind:"property"`)/`relation_types_*` | Sí |
| `predicates_list`: `list_predicates`, `predicates list` | Ninguno | Leer `predicates:` de `store.yaml`; `relation_types_list` | Sí |
| `predicates_read`: `predicate`, `predicates show` | Ninguno | `relation_types_read`; leer la declaración del store | Sí |
| `predicates_validate`: `check_predicates`, `predicates validate` | Ninguno | Validar la declaración al reconstruir (`stores build`/`stores check`); primitiva `validate` | Sí |
| `predicates_delete`: `remove_predicate`, `predicates remove` | Ninguno | Quitar la entrada de `predicates:` en `store.yaml` y reconstruir | Sí |
| `predicates_sync`: `sync_predicates`, `predicates sync` | Ninguno | La declaración versionada es la fuente: editar `store.yaml` y `stores build` sincroniza el índice | Sí |
| `predicates_export`: `export_predicates`, `predicates export` | Ninguno | Leer/exportar la sección `predicates:` de `store.yaml` (ya es el archivo versionado) | Sí |
| `stores_migrate_hashes`: `migrate_store_hash_names`, `stores migrate-hashes` | Ninguno | Ninguno: migración de una vez, ya hecha donde hizo falta; las lecturas aceptan ambos nombres (`hash_a`/`store_hash`) y un store viejo se reconstruye con `stores build` | Sí |
| `stores_migrate_layout`: `stores migrate-layout` (la taxonomía nombra como API a `store_is_prepared`) | **Sí.** deskops: `deskops/ops/migrations/sldb_layout.py:25` (el remedio que imprime `doctor`), `tests/test_doctor_sldb_layout.py:57,100,127`; también en prosa: `.claude/skills/deskops-workflow/SKILL.md:119`, `README.md:134`. graph_ui (solo tests): `tests/test_projection_views.py:204,211,227,235,248,253`, `tests/test_mindmap_endpoints.py:501,510,522,534,538`, `tests/test_mindmap_persistence.py:83,88,91,103`, `tests/test_mindmap_workspace_explorer.py:757,770,777,790,795` usan `store_is_prepared` | Cuando el consumidor migre: reconstruir el store (`stores build`) en vez de migrar el layout; para `store_is_prepared`, comprobar la lectura pública sin migrar (`read_store` no lanza / `open_store` deja el store preparado). deskops migró en 8133c4415 (`stores build`) y los tests de graph_ui en fc1d618 (`read_store` no lanza / lanza 'not prepared') | **Sí, fase 2**: fuera la CLI `stores migrate-layout` y `sldb.api.store_is_prepared` (la comprobación queda como detalle interno de `read_store`) |

## Qué salió de sldb en esta vuelta

- API: `add_predicate`, `check_predicates`, `export_predicates`,
  `list_predicates`, `predicate`, `remove_predicate`, `sync_predicates` y
  `migrate_store_hash_names` fuera de `sldb.api.__all__` y del código
  (`api/predicates.py`, `api/stores/migrate_hash_names.py` borrados).
- CLI: el grupo `predicates`, el grupo `legacy` completo, los alias de nivel
  superior `ls`, `get`, `glob`, `raw-find`, `recover`, `compose`, y
  `stores migrate-hashes`. Tests de esa superficie borrados o reescritos a la
  superficie pública; filas fuera de `command-taxonomy.md` y del cli-tree.
- No salió el dato: los predicados siguen viviendo en el índice y en la
  declaración `predicates:` de `store.yaml` (`PredicateEntry` no se tocó), y
  `docs recover` sigue resolviendo `[predicado:: [[destino]]]` contra ellos.
- Test del retiro: `test/project/test_retired_surface.py` (falla sin el borrado).

## Fase 2: lo que salió y lo que no queda

- Salió `stores migrate-layout` (CLI, `api/stores/migrate_layout.py` y su
  helper `rewrite_for_split`) y `sldb.api.store_is_prepared` (exportado en
  `sldb.api`); la comprobación de preparación sigue dentro de `read_store`,
  sin nombre público. Fuera también sus tests
  (tests/store/test_migrate_layout.py, en la ruta de tests anterior a Polylith, las aserciones de
  `test/components/sldb/stores/test_api_stores.py` reescritas contra `read_store`), su fila de
  `command-taxonomy.md`, su mención en `current-cli-tree.md` y su entrada en
  `contracts/layers.toml`. `test/project/test_retired_surface.py` fija que ya no existen.
- Revisión de lo marcado «muere» en `primitive-catalog.md` §4: son 10 filas
  (`addresses_read`, los siete `predicates_*`, `stores_migrate_hashes` y
  `stores_migrate_layout`). Con la fase 2 no queda ninguna viva en sldb:
  las nueve primeras salieron en la fase 1 y `stores_migrate_layout` en esta.

## Notas de reemplazo por consumidor (texto listo para enviar; no enviado)

### deskops

> En sldb salió la superficie vieja marcada «muere» en el catálogo de
> primitivas y **deskops no la usaba**: ningún código ni test de deskops llama
> a `sldb.api.add_predicate/list_predicates/predicate/check_predicates/
> remove_predicate/sync_predicates/export_predicates`, a `stores
> migrate-hashes`, ni a `legacy ls|get|glob|find|recover|compose` o a los
> alias `ls/get/glob/raw-find/recover/compose`. Nada que cambiar por eso; si
> algún script manual los usaba, el reemplazo es `docs show`/`fields show`/
> `find`/`docs select` (lecturas), `docs recover`/`docs compose` (enlaces) y,
> para el vocabulario de predicados, declarar `predicates:` en
> `.sldb/store.yaml` y correr `stores build`.
>
> Lo que **sí** usa deskops y **queda vivo en esta vuelta** es
> el comando stores migrate-layout (retirado el 2026-12-14): `deskops/ops/migrations/sldb_layout.py:25`
> arma el remedio que imprimen `doctor` e `init`, y lo fijan
> `tests/test_doctor_sldb_layout.py:57,100,127` (más la prosa de
> `.claude/skills/deskops-workflow/SKILL.md:119` y `README.md:134`). Cuando
> esa migración de una vez se retire, el cambio en deskops es: en
> `sldb_layout.remedy()` dejar de nombrar `stores migrate-layout` y decir que
> el store viejo se reconstruye (`sldb stores build --store <repo>/.sldb` tras
> actualizar el código, como ya hace la rama de integración), y actualizar las
> aserciones de `test_doctor_sldb_layout.py` y la prosa citados.

### specir

> En sldb salió la superficie vieja marcada «muere» (`predicates_*`,
> `addresses_read`/`legacy` y alias, `stores migrate-hashes`) y **specir no la
> usaba**: cero aciertos en su código y tests a los nombres de API ni a los
> comandos. Nada que cambiar. Si en el futuro hiciera falta el vocabulario de
> predicados de enlace, el camino es la declaración del store
> (`predicates:` en `store.yaml` + `stores build`) y `relation_types_*`, no
> resucitar el grupo predicates, retirado el 2026-12-14.

### graph_ui

> En sldb salió la superficie vieja marcada «muere» (`predicates_*`,
> `addresses_read`/`legacy` y alias, `stores migrate-hashes`) y **graph_ui no
> la usaba**: cero aciertos en código y tests (los `predicate(...)` de
> `docs/representacion/…/validar-vocabulario.py` son una función local suya,
> no la API de sldb). Nada que cambiar por eso.
>
> Lo que sí usan los tests de graph_ui y **queda vivo en esta vuelta** es
> `sldb.api.store_is_prepared` (`tests/test_projection_views.py:204,211,227,235,248,253`,
> `tests/test_mindmap_endpoints.py:501,510,522,534,538`,
> `tests/test_mindmap_persistence.py:83,88,91,103`,
> `tests/test_mindmap_workspace_explorer.py:757,770,777,790,795`). Cuando el
> comando `stores migrate-layout` se retire de verdad, esas aserciones se
> reemplazan comprobando la lectura pública sin migrar: un store sin preparar
> se reconoce porque `read_store` no lo puede leer (lanza `SLDBStoreError`:
> store not prepared) y `open_store` lo deja preparado; la preparación deja de
> ser un estado observable aparte.

### marcado

> En sldb salió la superficie vieja marcada «muere» (`predicates_*`,
> `addresses_read`/`legacy` y alias, `stores migrate-hashes`) y **marcado no
> la usaba**: cero aciertos en su código y tests a los nombres de API ni a los
> comandos. Nada que cambiar.
