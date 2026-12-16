# Deuda de anillos por módulo

Clase de página: medición. Fecha: 2026-11-30. Medido con `tools/check_axes.py` sobre el
contrato después de revisar el reparto (etapa 2b de
[`plan-refactor-modulos.md`](plan-refactor-modulos.md)): 27 ejes, uno por módulo de
[`modulos.md`](modulos.md), en ocho anillos (`k0` a `k5`, `lib`, `faces`).

Un import es deuda cuando va de un eje a otro que está en un anillo de más afuera. La lista
completa está en `contracts/anillos_deuda.toml` y solo puede achicarse.

## Total

| | Vara vieja (6 anillos, 33 ejes) | Etapa 2 (reparto del clasificador) | Etapa 2b (reparto revisado) |
|---|---|---|---|
| Imports hacia un anillo externo | 125 | 185 | 72 |
| Funciones o archivos sobre el techo de tamaño | 3 | 3 | 3 |
| Llamadas a git fuera de los puertos | 0 | 0 | 0 |

Por tipo:

| Tipo de import | Etapa 2 | Etapa 2b |
|---|---|---|
| del kernel a una librería | 137 | 65 |
| dentro del kernel, hacia un nivel más alto | 24 | 7 |
| de una librería o del kernel a una cara | 24 | 0 |

12 de las 72 entradas salen de un `__init__.py`: son reexportaciones de una carpeta cuyos
archivos están en módulos distintos.

## Por qué bajó de 185 a 72

No se tocó código: ningún archivo cambió de carpeta ni de imports. Lo que cambió es en qué
eje está cada archivo. Se revisaron los 438 archivos donde el clasificador dudó: 144 cambiaron
de eje, 293 quedaron donde estaban y 1 (`api/edges/referrers.py`) quedó en `sosten` por decisión posterior. Fuera de esa lista se movieron 11 más
(el resto de la carpeta `mcp/`, `models/__init__.py`, `models/notation_models.py` y
`store/graph/backend/__init__.py`).

De las 185 entradas, 64 siguen, 121 salieron y entraron 8. En las 129 que salieron o entraron
cambió de eje el archivo que importa, el importado o los dos; ninguna otra entrada se tocó.

Las 121 que salieron:

- 77 porque cambió de eje el archivo que importa. La mayoría eran archivos puestos en un
  módulo del kernel que conocen modelos de documento, una notación o un formato: los
  segmentos de extracción (de `anclaje` a `documentos`), el cargador `store/query.py` (de
  `consulta` a `documentos`), `store/edge_rebuild.py` y `store/edge_sync.py` (de `grafo` a
  `admin_del_store`), los registros de `api/records/` (de `grafo` a `documentos`). Ese import
  sigue existiendo: ahora es de librería a librería y lo cuenta la puerta `--libs`.
- 34 porque cambió de eje el archivo importado. Por ejemplo `store/documents_hash.py`,
  `store/built_cache.py` y los registros de `store/models/` pasaron a `grafo`; los lectores
  de nodos de `code/` pasaron a `arboles`.
- 10 por las dos cosas a la vez.
- Dentro de esas, las 24 hacia una cara: toda la carpeta `mcp/` quedó en la cara `mcp`.

Las 8 que entraron son dependencias que ahora se ven:

| Archivo | Importa | Qué muestra |
|---|---|---|
| `api/anchors/__init__.py` (`anclaje`) | `api.anchors.resolve_pointers` (`semantica`) | la fachada de anclas reexporta el cruce de anclas con etiquetas |
| `api/anchors/anchor_docs.py` (`anclaje`) | `store.query` (`documentos`) | anclaje carga documentos con modelo |
| `api/records/extract.py` (`arboles`) | `api.records.utils` (`documentos`) | usa un ayudante de un archivo que conoce el esquema de campos |
| `api/where.py` (`consulta`) | `api.records.record_filters` (`documentos`) | el filtro `where` se evalúa sobre registros de documentos |
| `store/graph/__init__.py` (`grafo`) | `store.graph.ingest_sldb` (`admin_del_store`) | la fachada del grafo reexporta la ingesta de un formato de exportación |
| `store/graph/__init__.py` (`grafo`) | `store.graph.neighborhood` (`analisis_de_grafo`) | la fachada del grafo reexporta el recorrido de vecindad |
| `store/graph/language/predicate_view.py` (`consulta`) | `store.graph.language.semantic_scope` (`semantica`) | el evaluador de predicados conoce las etiquetas |
| `store/link_path.py` (`grafo`) | `store.catalog` (`varios_stores`) | leer un enlace entre stores usa el catálogo global |

Lo que no se movió aunque dependa de los modelos: el motor de render (`core/renderer.py`,
casi todo `core/renderer_engine/`) sigue en `proyeccion` y los manejadores de `core/handlers/` en
`arboles`. Son el kernel que hoy depende de los modelos; invertir eso es la etapa 3, y
sacarlos del kernel en el contrato solo escondería esa deuda.

## Imports hacia un anillo externo, por par de módulos

| Eje origen | Anillo | Eje destino | Anillo | Imports |
|---|---|---|---|---|
| `grafo` | k1 | `modelos` | lib | 11 |
| `grafo` | k1 | `varios_stores` | lib | 7 |
| `anclaje` | k3 | `documentos` | lib | 4 |
| `anclaje` | k3 | `modelos` | lib | 4 |
| `grafo` | k1 | `relaciones` | lib | 4 |
| `proyeccion` | k4 | `modelos_base` | lib | 4 |
| `sosten` | k5 | `relaciones` | lib | 4 |
| `consulta` | k2 | `documentos` | lib | 3 |
| `grafo` | k1 | `consulta` | k2 | 3 |
| `anclaje` | k3 | `codigo_a_documentos` | lib | 2 |
| `arboles` | k2 | `anclaje` | k3 | 2 |
| `arboles` | k2 | `modelos_base` | lib | 2 |
| `consulta` | k2 | `semantica` | lib | 2 |
| `consulta` | k2 | `varios_stores` | lib | 2 |
| `grafo` | k1 | `analisis_de_grafo` | lib | 2 |
| `grafo` | k1 | `semantica` | lib | 2 |
| `sosten` | k5 | `grafo_de_proyecto` | lib | 2 |
| `anclaje` | k3 | `admin_del_store` | lib | 1 |
| `anclaje` | k3 | `modelos_base` | lib | 1 |
| `anclaje` | k3 | `proyeccion` | k4 | 1 |
| `anclaje` | k3 | `semantica` | lib | 1 |
| `arboles` | k2 | `documentos` | lib | 1 |
| `consulta` | k2 | `analisis_de_grafo` | lib | 1 |
| `consulta` | k2 | `modelos` | lib | 1 |
| `grafo` | k1 | `admin_del_store` | lib | 1 |
| `grafo` | k1 | `anclaje` | k3 | 1 |
| `grafo` | k1 | `git_encima` | lib | 1 |
| `grafo` | k1 | `modelos_base` | lib | 1 |
| `sosten` | k5 | `varios_stores` | lib | 1 |
| **Total** | | | | **72** |

## Los 15 archivos destino más citados

| Archivo destino | Eje | Anillo | Imports que le llegan desde más adentro |
|---|---|---|---|
| `components/sldb/store/model_contract.py` | `modelos` | lib | 9 |
| `components/sldb/stores/schema/model_registry/model_reference.py` | `modelos` | lib | 2 |
| `components/sldb/code/fingerprints.py` | `anclaje` | k3 | 2 |
| `components/sldb/code/scan.py` | `codigo_a_documentos` | lib | 2 |
| `components/sldb/core/contracts/__init__.py` | `modelos_base` | lib | 2 |
| `components/sldb/models/structured_doc.py` | `modelos_base` | lib | 2 |
| `components/sldb/store/edge_index/federation.py` | `varios_stores` | lib | 2 |
| `components/sldb/store/edge_index/unresolved_reference.py` | `relaciones` | lib | 2 |
| `components/sldb/store/graph/language/contract_hash.py` | `modelos` | lib | 2 |
| `components/sldb/store/migration.py` | `varios_stores` | lib | 2 |
| `components/sldb/store/model_origin.py` | `varios_stores` | lib | 2 |
| `components/sldb/store/models/model_entry.py` | `modelos` | lib | 2 |
| `components/sldb/store/query_engine/store_prefix.py` | `varios_stores` | lib | 2 |
| `components/sldb/stores/check_doc_anchors.py` | `admin_del_store` | lib | 1 |
| `components/sldb/anchors/resolve_pointers.py` | `semantica` | lib | 1 |

## Imports entre librerías (puerta `--libs`)

Desde esta etapa es una puerta: un eje del anillo `lib` puede importar a otro eje `lib` solo
si lo nombra en el campo `libs` de su `[[axis]]` en `contracts/layers.toml`
(`python tools/check_axes.py --libs`). Un par sin declarar falla; un par declarado que ya nadie
usa solo se avisa. Cuenta imports de un archivo a un módulo de Python, igual que la puerta de
anillos (ve los relativos y los diferidos, no los de `TYPE_CHECKING`).

La línea base son los pares que existen hoy: 390 imports en 98 pares (con el reparto del
clasificador eran 443 en 105). No se cortó ninguno.

Ciclos: las 17 librerías forman un solo nudo, desde cualquiera se llega a todas las demás. 32
pares se importan en los dos sentidos; los más pesados son `admin_del_store` y `documentos`
(16 y 12), `documentos` y `lotes` (10 y 11), `documentos` y `modelos` (25 y 2),
`admin_del_store` y `modelos` (16 y 5), `admin_del_store` y `varios_stores` (12 y 5).

| Librería origen | Librería destino | Imports |
|---|---|---|
| `documentos` | `modelos` | 25 |
| `documentos` | `modelos_base` | 19 |
| `admin_del_store` | `documentos` | 16 |
| `admin_del_store` | `modelos` | 16 |
| `admin_del_store` | `varios_stores` | 12 |
| `documentos` | `admin_del_store` | 12 |
| `codigo_de_modelo` | `modelos` | 11 |
| `lotes` | `documentos` | 11 |
| `documentos` | `lotes` | 10 |
| `documentos` | `reglas` | 10 |
| `modelos` | `modelos_base` | 10 |
| `admin_del_store` | `git_encima` | 8 |
| `admin_del_store` | `semantica` | 8 |
| `notacion` | `modelos_base` | 8 |
| `varios_stores` | `modelos` | 8 |
| `documentos` | `varios_stores` | 7 |
| `semantica` | `reglas` | 7 |
| `codigo_a_documentos` | `modelos_base` | 6 |
| `admin_del_store` | `modelos_base` | 5 |
| `modelos` | `admin_del_store` | 5 |
| `notacion` | `reglas` | 5 |
| `relaciones` | `grafo_de_proyecto` | 5 |
| `relaciones` | `modelos` | 5 |
| `semantica` | `documentos` | 5 |
| `varios_stores` | `admin_del_store` | 5 |
| `admin_del_store` | `reglas` | 4 |
| `codigo_a_documentos` | `semantica` | 4 |
| `documentos` | `enlaces` | 4 |
| `documentos` | `semantica` | 4 |
| `grafo_de_proyecto` | `documentos` | 4 |
| `notacion` | `documentos` | 4 |
| `reglas` | `modelos` | 4 |
| `reglas` | `modelos_base` | 4 |
| `relaciones` | `documentos` | 4 |
| `admin_del_store` | `relaciones` | 3 |
| `analisis_de_grafo` | `admin_del_store` | 3 |
| `codigo_de_modelo` | `documentos` | 3 |
| `codigo_de_modelo` | `modelos_base` | 3 |
| `documentos` | `relaciones` | 3 |
| `enlaces` | `documentos` | 3 |
| `grafo_de_proyecto` | `relaciones` | 3 |
| `lotes` | `modelos` | 3 |
| `notacion` | `varios_stores` | 3 |
| `reglas` | `admin_del_store` | 3 |
| `reglas` | `documentos` | 3 |
| `reglas` | `semantica` | 3 |
| `relaciones` | `modelos_base` | 3 |
| `similitud` | `admin_del_store` | 3 |
| `similitud` | `documentos` | 3 |
| `similitud` | `notacion` | 3 |
| `similitud` | `varios_stores` | 3 |
| `varios_stores` | `documentos` | 3 |
| `codigo_a_documentos` | `documentos` | 2 |
| `documentos` | `similitud` | 2 |
| `git_encima` | `documentos` | 2 |
| `modelos` | `documentos` | 2 |
| `modelos_base` | `analisis_de_grafo` | 2 |
| `notacion` | `codigo_a_documentos` | 2 |
| `notacion` | `relaciones` | 2 |
| `notacion` | `similitud` | 2 |
| `reglas` | `relaciones` | 2 |
| `relaciones` | `admin_del_store` | 2 |
| `relaciones` | `notacion` | 2 |
| `relaciones` | `varios_stores` | 2 |
| `semantica` | `modelos_base` | 2 |
| `similitud` | `modelos` | 2 |
| `similitud` | `semantica` | 2 |
| `admin_del_store` | `grafo_de_proyecto` | 1 |
| `admin_del_store` | `lotes` | 1 |
| `analisis_de_grafo` | `modelos` | 1 |
| `codigo_a_documentos` | `notacion` | 1 |
| `documentos` | `notacion` | 1 |
| `grafo_de_proyecto` | `admin_del_store` | 1 |
| `lotes` | `admin_del_store` | 1 |
| `lotes` | `modelos_base` | 1 |
| `lotes` | `reglas` | 1 |
| `lotes` | `relaciones` | 1 |
| `modelos` | `codigo_de_modelo` | 1 |
| `modelos` | `lotes` | 1 |
| `modelos` | `relaciones` | 1 |
| `modelos` | `semantica` | 1 |
| `modelos` | `varios_stores` | 1 |
| `modelos_base` | `documentos` | 1 |
| `modelos_base` | `reglas` | 1 |
| `modelos_base` | `semantica` | 1 |
| `notacion` | `admin_del_store` | 1 |
| `notacion` | `analisis_de_grafo` | 1 |
| `notacion` | `grafo_de_proyecto` | 1 |
| `reglas` | `analisis_de_grafo` | 1 |
| `reglas` | `varios_stores` | 1 |
| `relaciones` | `lotes` | 1 |
| `relaciones` | `reglas` | 1 |
| `semantica` | `admin_del_store` | 1 |
| `semantica` | `analisis_de_grafo` | 1 |
| `semantica` | `modelos` | 1 |
| `varios_stores` | `git_encima` | 1 |
| `varios_stores` | `modelos_base` | 1 |
| `varios_stores` | `semantica` | 1 |
| **Total** | | **390** |
