# Deuda de anillos por módulo

Clase de página: medición. Fecha: 2026-11-28. Medido con `tools/check_axes.py` sobre el
contrato de la etapa 2 de [`plan-refactor-modulos.md`](plan-refactor-modulos.md): 27 ejes, uno
por módulo de [`modulos.md`](modulos.md), en ocho anillos (`k0` a `k5`, `lib`, `faces`).

Un import es deuda cuando va de un eje a otro que está en un anillo de más afuera. La lista
completa está en `contracts/anillos_deuda.toml` y solo puede achicarse. En esta etapa no se
intentó bajarla: solo medirla con la vara nueva.

## Total

| | Antes (6 anillos, 33 ejes) | Ahora (8 anillos, 27 ejes) |
|---|---|---|
| Imports hacia un anillo externo | 125 | 185 |
| Funciones o archivos sobre el techo de tamaño | 3 | 3 |
| Llamadas a git fuera de los puertos | 0 | 0 |

De las 125 entradas de antes, 8 siguen en la lista nueva y 117 salieron. Las otras 177 son nuevas.

Por tipo:

| Tipo de import | Entradas |
|---|---|
| del kernel a una librería | 137 |
| dentro del kernel, hacia un nivel más alto | 24 |
| de una librería o del kernel a una cara | 24 |

17 de las 185 entradas salen de un `__init__.py`: son reexportaciones de una carpeta
cuyos archivos quedaron en módulos distintos.

Los 24 imports hacia una cara salen todos de archivos de la carpeta `mcp/` que el clasificador
puso en una librería (documentos, lotes, relaciones y otras) y que importan a sus vecinos de la
cara `mcp`.

## Por qué cambió el número

La vara es otra y es más estricta. Antes había seis anillos y casi todo el almacén, la
consulta, el grafo y buena parte de las operaciones compartían uno solo (`0b`): un import entre
ellos nunca contaba. Ahora el kernel tiene seis niveles propios (`k0` a `k5`) y todo lo que no
es kernel está un anillo más afuera (`lib`). Con eso aparecen dos clases de import que antes
no se veían: los de un módulo del kernel hacia una librería (sobre todo hacia la base de los
modelos, los modelos y los documentos, que hoy son el centro de hecho), y los de un nivel del
kernel hacia otro más alto (por ejemplo de grafo a consulta o a anclaje).

Al mismo tiempo salieron casi todas las entradas viejas. Abrir y ubicar un store quedaron en
`grafo`, que es `k1`, y `runtime/validation.py` quedó en una librería: quienes los importan ya
no van hacia afuera. Y varios ejes viejos de anillos altos (`op_almacen`, `vistas`,
`recuperacion`, `adaptadores`) son ahora librerías, todas en el mismo anillo, así que los
imports entre ellas no cuentan aquí (están en la tabla del final).

El reparto de archivos en módulos lo hizo un clasificador y no está revisado
(`contracts/modulos_por_revisar.toml`). Parte de esta deuda es código que de verdad mira hacia
afuera y parte es un archivo puesto en el módulo equivocado. Mover un archivo de eje en el
contrato cambia la cuenta.

## Imports hacia un anillo externo, por par de módulos

| Eje origen | Anillo | Eje destino | Anillo | Imports |
|---|---|---|---|---|
| `grafo` | k1 | `modelos` | lib | 14 |
| `grafo` | k1 | `documentos` | lib | 13 |
| `anclaje` | k3 | `notacion` | lib | 7 |
| `arboles` | k2 | `anclaje` | k3 | 7 |
| `consulta` | k2 | `documentos` | lib | 7 |
| `grafo` | k1 | `varios_stores` | lib | 7 |
| `anclaje` | k3 | `modelos` | lib | 6 |
| `anclaje` | k3 | `modelos_base` | lib | 6 |
| `documentos` | lib | `mcp` | faces | 6 |
| `grafo` | k1 | `modelos_base` | lib | 6 |
| `lotes` | lib | `mcp` | faces | 6 |
| `arboles` | k2 | `codigo_a_documentos` | lib | 5 |
| `grafo` | k1 | `admin_del_store` | lib | 5 |
| `grafo` | k1 | `consulta` | k2 | 5 |
| `grafo` | k1 | `relaciones` | lib | 5 |
| `anclaje` | k3 | `codigo_a_documentos` | lib | 4 |
| `anclaje` | k3 | `documentos` | lib | 4 |
| `anclaje` | k3 | `semantica` | lib | 4 |
| `consulta` | k2 | `analisis_de_grafo` | lib | 4 |
| `consulta` | k2 | `semantica` | lib | 4 |
| `grafo` | k1 | `analisis_de_grafo` | lib | 4 |
| `proyeccion` | k4 | `modelos_base` | lib | 4 |
| `analisis_de_grafo` | lib | `mcp` | faces | 3 |
| `notacion` | lib | `mcp` | faces | 3 |
| `reglas` | lib | `mcp` | faces | 3 |
| `sosten` | k5 | `grafo_de_proyecto` | lib | 3 |
| `sosten` | k5 | `relaciones` | lib | 3 |
| `anclaje` | k3 | `proyeccion` | k4 | 2 |
| `arboles` | k2 | `accion` | k5 | 2 |
| `arboles` | k2 | `modelos_base` | lib | 2 |
| `arboles` | k2 | `proyeccion` | k4 | 2 |
| `consulta` | k2 | `modelos_base` | lib | 2 |
| `consulta` | k2 | `varios_stores` | lib | 2 |
| `grafo` | k1 | `anclaje` | k3 | 2 |
| `grafo` | k1 | `semantica` | lib | 2 |
| `proyeccion` | k4 | `notacion` | lib | 2 |
| `puertos` | k0 | `grafo` | k1 | 2 |
| `relaciones` | lib | `mcp` | faces | 2 |
| `accion` | k5 | `modelos_base` | lib | 1 |
| `accion` | k5 | `reglas` | lib | 1 |
| `admin_del_store` | lib | `mcp` | faces | 1 |
| `anclaje` | k3 | `admin_del_store` | lib | 1 |
| `anclaje` | k3 | `reglas` | lib | 1 |
| `consulta` | k2 | `modelos` | lib | 1 |
| `errores` | k0 | `grafo` | k1 | 1 |
| `grafo` | k1 | `git_encima` | lib | 1 |
| `proyeccion` | k4 | `accion` | k5 | 1 |
| `proyeccion` | k4 | `admin_del_store` | lib | 1 |
| `proyeccion` | k4 | `documentos` | lib | 1 |
| `proyeccion` | k4 | `modelos` | lib | 1 |
| `puertos` | k0 | `documentos` | lib | 1 |
| `sosten` | k5 | `documentos` | lib | 1 |
| `sosten` | k5 | `varios_stores` | lib | 1 |
| **Total** | | | | **185** |

## Los 15 archivos destino más citados

| Archivo destino | Eje | Anillo | Imports que le llegan desde más adentro |
|---|---|---|---|
| `src/sldb/store/model_contract.py` | `modelos` | lib | 10 |
| `src/sldb/mcp/addresses.py` | `mcp` | faces | 6 |
| `src/sldb/store/documents_hash.py` | `documentos` | lib | 6 |
| `src/sldb/api/model_registry/model_reference.py` | `modelos` | lib | 5 |
| `src/sldb/mcp/changes/base.py` | `mcp` | faces | 5 |
| `src/sldb/code/readers.py` | `codigo_a_documentos` | lib | 4 |
| `src/sldb/mcp/paging.py` | `mcp` | faces | 4 |
| `src/sldb/models/structured_doc.py` | `modelos_base` | lib | 4 |
| `src/sldb/store/codec.py` | `modelos_base` | lib | 4 |
| `src/sldb/store/graph/language/predicate_view.py` | `analisis_de_grafo` | lib | 4 |
| `src/sldb/core/handlers/base.py` | `accion` | k5 | 3 |
| `src/sldb/core/handlers/utils.py` | `anclaje` | k3 | 3 |
| `src/sldb/mcp/changes/__init__.py` | `mcp` | faces | 3 |
| `src/sldb/mcp/read/miss.py` | `mcp` | faces | 3 |
| `src/sldb/store/built_cache.py` | `admin_del_store` | lib | 3 |

## Imports entre librerías (informativo)

No es una puerta todavía. Una librería que importa a otra no viola los anillos, porque las dos
están en `lib`. La etapa siguiente del plan propone que una librería no importe a otra salvo
que esté declarado; esta tabla es el punto de partida. Cuenta imports de un archivo a un
módulo de Python, igual que la puerta de anillos (ve los relativos y los diferidos, no los de
`TYPE_CHECKING`).

Son 443 imports en 105 pares.

| Librería origen | Librería destino | Imports |
|---|---|---|
| `documentos` | `modelos` | 27 |
| `admin_del_store` | `documentos` | 24 |
| `admin_del_store` | `modelos` | 24 |
| `documentos` | `modelos_base` | 19 |
| `codigo_de_modelo` | `modelos` | 13 |
| `documentos` | `admin_del_store` | 13 |
| `modelos` | `modelos_base` | 13 |
| `admin_del_store` | `varios_stores` | 12 |
| `lotes` | `documentos` | 12 |
| `grafo_de_proyecto` | `relaciones` | 11 |
| `notacion` | `documentos` | 11 |
| `documentos` | `lotes` | 10 |
| `documentos` | `reglas` | 10 |
| `notacion` | `modelos_base` | 9 |
| `admin_del_store` | `git_encima` | 8 |
| `admin_del_store` | `semantica` | 8 |
| `varios_stores` | `modelos` | 8 |
| `documentos` | `varios_stores` | 7 |
| `modelos` | `admin_del_store` | 7 |
| `similitud` | `documentos` | 7 |
| `varios_stores` | `admin_del_store` | 6 |
| `codigo_a_documentos` | `modelos_base` | 5 |
| `codigo_de_modelo` | `documentos` | 5 |
| `modelos` | `documentos` | 5 |
| `notacion` | `reglas` | 5 |
| `relaciones` | `grafo_de_proyecto` | 5 |
| `semantica` | `reglas` | 5 |
| `similitud` | `notacion` | 5 |
| `admin_del_store` | `reglas` | 4 |
| `grafo_de_proyecto` | `documentos` | 4 |
| `notacion` | `admin_del_store` | 4 |
| `notacion` | `varios_stores` | 4 |
| `reglas` | `documentos` | 4 |
| `reglas` | `modelos` | 4 |
| `reglas` | `semantica` | 4 |
| `relaciones` | `documentos` | 4 |
| `admin_del_store` | `notacion` | 3 |
| `analisis_de_grafo` | `notacion` | 3 |
| `documentos` | `enlaces` | 3 |
| `documentos` | `notacion` | 3 |
| `documentos` | `relaciones` | 3 |
| `documentos` | `semantica` | 3 |
| `lotes` | `modelos` | 3 |
| `lotes` | `reglas` | 3 |
| `modelos` | `semantica` | 3 |
| `modelos_base` | `semantica` | 3 |
| `reglas` | `analisis_de_grafo` | 3 |
| `reglas` | `modelos_base` | 3 |
| `relaciones` | `modelos_base` | 3 |
| `similitud` | `admin_del_store` | 3 |
| `admin_del_store` | `modelos_base` | 2 |
| `analisis_de_grafo` | `admin_del_store` | 2 |
| `codigo_a_documentos` | `documentos` | 2 |
| `codigo_a_documentos` | `notacion` | 2 |
| `codigo_de_modelo` | `modelos_base` | 2 |
| `documentos` | `similitud` | 2 |
| `enlaces` | `documentos` | 2 |
| `git_encima` | `documentos` | 2 |
| `modelos_base` | `analisis_de_grafo` | 2 |
| `modelos_base` | `notacion` | 2 |
| `notacion` | `analisis_de_grafo` | 2 |
| `notacion` | `relaciones` | 2 |
| `reglas` | `admin_del_store` | 2 |
| `reglas` | `relaciones` | 2 |
| `relaciones` | `modelos` | 2 |
| `relaciones` | `notacion` | 2 |
| `relaciones` | `varios_stores` | 2 |
| `semantica` | `admin_del_store` | 2 |
| `semantica` | `documentos` | 2 |
| `similitud` | `modelos` | 2 |
| `admin_del_store` | `grafo_de_proyecto` | 1 |
| `admin_del_store` | `lotes` | 1 |
| `admin_del_store` | `relaciones` | 1 |
| `analisis_de_grafo` | `modelos` | 1 |
| `analisis_de_grafo` | `semantica` | 1 |
| `codigo_a_documentos` | `semantica` | 1 |
| `codigo_de_modelo` | `lotes` | 1 |
| `grafo_de_proyecto` | `admin_del_store` | 1 |
| `lotes` | `admin_del_store` | 1 |
| `lotes` | `modelos_base` | 1 |
| `lotes` | `relaciones` | 1 |
| `modelos` | `codigo_de_modelo` | 1 |
| `modelos` | `enlaces` | 1 |
| `modelos` | `lotes` | 1 |
| `modelos` | `notacion` | 1 |
| `modelos` | `varios_stores` | 1 |
| `modelos_base` | `codigo_a_documentos` | 1 |
| `notacion` | `codigo_a_documentos` | 1 |
| `notacion` | `grafo_de_proyecto` | 1 |
| `notacion` | `modelos` | 1 |
| `notacion` | `semantica` | 1 |
| `notacion` | `similitud` | 1 |
| `reglas` | `varios_stores` | 1 |
| `relaciones` | `admin_del_store` | 1 |
| `relaciones` | `lotes` | 1 |
| `relaciones` | `reglas` | 1 |
| `semantica` | `analisis_de_grafo` | 1 |
| `similitud` | `analisis_de_grafo` | 1 |
| `similitud` | `semantica` | 1 |
| `similitud` | `varios_stores` | 1 |
| `varios_stores` | `documentos` | 1 |
| `varios_stores` | `git_encima` | 1 |
| `varios_stores` | `modelos_base` | 1 |
| `varios_stores` | `notacion` | 1 |
| `varios_stores` | `semantica` | 1 |
| **Total** | | **443** |
