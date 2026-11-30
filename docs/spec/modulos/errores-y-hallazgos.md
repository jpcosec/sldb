# Módulo Errores y hallazgos

Estado: borrador, sin aprobar. Fecha: 2026-11-30. Es el spec del módulo, no del código de hoy.
Una forma de comprobarlo está en `docs/spec/lean/SldbSpec/Modulos/Hallazgos.lean`.

## Qué hace

Es el lenguaje común con que cualquier módulo dice que algo no se hizo o que algo no calza. Es
también el vocabulario base de todo el kernel: la lectura de tres casos, el alcance y la
respuesta, y qué es una respuesta honesta están aquí, y los demás módulos usan estos y no
definen los suyos.

Fija cinco cosas:

1. Todo hallazgo tiene una clase: esperado, reparable o error.
2. Lo esperable nunca frena. Un error dice cómo se repara.
3. Una operación que no se hizo lo dice, y no queda a medias.
4. Una lectura que no miró todo lo dice, y dice por qué.
5. Un módulo del kernel no clasifica. Arma avisos (un hallazgo sin clase). La clase la pone
   quien expone la operación, con la política del store.

Las tres primeras salen de la regla de JP del 2026-11-28
(`docs/spec/mecanismos/estado-y-git.md`). La cuarta, del principio 8.

## Qué no hace

- No trae ninguna lista de estados. Qué estado es de qué clase lo dice la política de cada
  store. El módulo la recibe como dato.
- No repara. Fija cómo se atiende un reparable; el arreglo lo entrega quien encontró el
  problema.
- No guarda nada y no habla con afuera.
- No conoce el grafo. Un hallazgo es un valor que se entrega, no un hecho del grafo.
- No decide el código de salida ni cómo se muestra un hallazgo. Eso es de cada cara.
- No usa ningún otro módulo: ni el grafo ni el spec general. Lo que necesita lo trae.

## Entradas y salidas

| Operación | Recibe | Entrega | Qué cambia |
|---|---|---|---|
| clasificar | la política del store; lo encontrado (estado, origen, si se puede rehacer, código, sujeto, qué pasó, lo no mirado) | un hallazgo con su clase | nada |
| juntar | los informes de varias operaciones | el resultado de cada una, en orden, y todos los hallazgos | nada |
| frena | unos hallazgos | sí o no | nada |
| atender | qué parte del estado no es caché; un arreglo; un hallazgo; el estado | el estado arreglado y el hallazgo como esperado; o el estado igual y el hallazgo como error; o el estado y el hallazgo iguales, si el hallazgo no era reparable | la caché del estado que le pasan, y solo si el arreglo sirve |

### El vocabulario base

Estas definiciones son de este módulo y las usa todo el kernel:

- **Lectura**: lo que se contesta al pedir leer algo. Tiene tres casos: hay (con el valor), no
  hay, o no pude (con el motivo). "No hay" es distinto de "no pude mirar" (principio 8). Es la
  única lectura de tres casos del kernel.
- **Escritura**: lo que se contesta al pedir escribir: listo, o no pude (con el motivo).
- **Alcance**: hasta dónde miró una consulta. Es todo, una parte (y dice qué faltó) o nada (y
  dice por qué).
- **Respuesta**: lo hallado y su alcance. No se puede armar una respuesta sin alcance.
- **Respuesta honesta** respecto de lo que se preguntó: no inventa (todo lo hallado cumple lo
  preguntado); si dice "todo", no se le escapó nada; si dice "nada", no entrega nada. Es la
  única definición de "honesta" o "fiel" del kernel. No impide ser evasivo: contestar siempre
  "nada" es honesto. Cuándo hay obligación de mirar lo dice el contrato de cada módulo.
- **Juntar dos alcances**: lo que faltó en cualquiera de los dos falta en el cruce. El cruce
  dice "todo" solo si los dos dijeron "todo", y dice "nada" si alguno dijo "nada". La clase
  del resultado no depende del orden.

### El hallazgo

Un hallazgo dice:

- **código**: un nombre estable;
- **sujeto**: de qué se habla;
- **qué pasó**;
- **clase**: esperado, reparable o error;
- **origen**: de dónde sale;
- **lo no mirado**: qué quedó sin mirar por esto, si algo quedó.

Las clases (en `docs/spec/mecanismos/estado-y-git.md` la primera se llama "hecho"; aquí no,
para no confundirla con el hecho del grafo):

| Clase | Qué pasa | Qué obliga a decir |
|---|---|---|
| esperado | se informa y no detiene nada | si sale de un arreglo, qué se arregló |
| reparable | se arregla solo la primera vez que se ve | cómo se repara a mano si el arreglo falla |
| error | detiene la operación que lo encontró, y solo esa | cómo se repara |

El origen tiene tres casos:

| Origen | Qué es |
|---|---|
| estado de afuera | cómo están las cosas afuera: un puerto contestó "hay esto" o "no hay" |
| falla | un puerto contestó "no pude" |
| adentro | algo del grafo o del store no calza |

"Lo no mirado" va aparte de la clase. Un store enlazado que no está es esperado, y aun así
deja algo sin mirar.

### La política y lo encontrado

La política dice, para cada estado que un proyecto nombra: esperado, reparable (con cómo se
repara a mano) o error (con cómo se repara).

Lo encontrado es lo que un módulo vio, antes de clasificarlo. Trae además si se puede rehacer
(caché, lo calculado).

### El arreglo

Un arreglo tiene tres partes: cómo se comprueba si el problema está, cómo se intenta arreglar,
y qué dice haber hecho.

Un arreglo **sirve** cuando dio un estado nuevo, ahí el problema ya no está, y lo que no es
caché quedó igual. Lo que no es caché es lo declarado y lo observado.

### El informe de una operación

Una operación termina de una de tres formas, y entrega su resultado junto con sus hallazgos:

| Resultado | Qué quiere decir |
|---|---|
| se hizo | cambió lo que tenía que cambiar |
| no hacía falta | no había nada que hacer; no es un error |
| no se hizo | no cumplió su condición, o encontró un error. Trae al menos un hallazgo que dice por qué, de cualquier clase |

Un "no se hizo" no siempre trae un error. Un choque al editar es "no se hizo" por cómo están
las cosas afuera, y eso nunca es un error. Un error, en cambio, siempre detiene la operación.

### El informe de una lectura

Una respuesta, con su alcance (todo, una parte, nada), más sus hallazgos.

### Lo que un módulo del kernel informa: avisos

Un módulo del kernel no sabe qué clase tiene lo que encontró: eso lo dice la política del
store, que es de afuera. Por eso informa con valores sin clase:

- **Aviso**: un hallazgo sin clase. Lleva el nombre del estado, de qué se habla, qué pasó, de
  dónde sale y qué quedó sin mirar. Un aviso nunca dice que se puede rehacer.
- **Aviso de falla**: el aviso de un puerto que contestó "no pude". Lo arma el módulo que llamó
  al puerto. Su texto de "qué pasó" incluye el motivo y nunca está vacío.
- **Aviso de no miré**: el aviso de quien no pudo mirar, con su porqué.
- **Reporte**: lo que una operación de un módulo informa: cómo terminó y sus avisos. Está bien
  hecho si todo aviso dice qué pasó, y si un "no se hizo" trae al menos un aviso.
- **Mirada**: lo que una lectura de un módulo entrega: la respuesta y sus avisos. Está bien
  hecha si todo lo que el alcance dice que faltó tiene un aviso que lo explica, y si un aviso
  dejó algo sin mirar la respuesta no dice "todo".
- **Vista**: la lectura de un solo valor. Es "vio" (con el valor) o "no se miró" (con al menos
  un aviso, y por construcción no se puede armar sin él). Es el único "no se pudo mirar" del
  kernel. Como mirada, "vio" es todo con el valor, y "no se miró" es nada, sin nada hallado, con
  sus avisos.

### Exponer una operación

Quien expone una operación de un módulo (una cara, o un módulo que la usa) clasifica los avisos
de su reporte con la política. Si alguno queda como error, la operación no se hace y el estado
queda igual. Si no, entrega lo que la operación hizo y el resultado que ella dijo. Exponer no es
una de las cuatro operaciones del módulo: es lo que hace quien las usa.

## Qué necesita de otros

| De quién | Qué necesita | Qué da por cumplido |
|---|---|---|
| Ningún módulo del kernel | nada. Este módulo no usa a ningún otro: los demás lo usan a él | nada |
| El spec general, principio 8 | nada. Lo dice como principio; las definiciones de alcance, respuesta y respuesta honesta son de este módulo | nada |
| La política del store | qué clase tiene cada estado. Llega como dato | no está dicho de qué módulo es. Dónde se declara y con qué forma es de la administración del store, que está fuera del kernel |
| Quien encontró el problema | el arreglo, y si lo encontrado se puede rehacer | nada: atender no confía en el arreglo (HAL-15) |
| Quien llama a atender | qué parte del estado no es caché | no está dicho quién lo define |

## Invariantes

En `En Lean:` los nombres son de `Hallazgos.lean`. El contrato del módulo es
`ModuloHallazgos.Cumple`. HAL-1 a HAL-17 son de las cuatro operaciones. HAL-18 a HAL-25 se le
exigen a quien informa. HAL-26 a HAL-28 son lo que el módulo no hace. HAL-29 en adelante son
del vocabulario base, los avisos y exponer.

### De cada operación

Clasificar:

- **HAL-1.** Para toda política y todo lo encontrado, el hallazgo que clasificar entrega tiene el mismo código, sujeto, qué pasó, origen y lo no mirado que lo encontrado.
  - Cómo se comprobaría: **por propiedad**. Se generan políticas y encontrados y se comparan los cinco datos.
  - En Lean: ley `ModuloHallazgos.Cumple.conserva`, `Hallazgos.lean`.
- **HAL-2.** Para toda política, lo encontrado con origen "estado de afuera" nunca queda con clase error.
  - Cómo se comprobaría: **por propiedad**. Se prueba también con una política que llama error a todo.
  - En Lean: ley `ModuloHallazgos.Cumple.piso`, `Hallazgos.lean`.
- **HAL-3.** Para toda política, si clasificar entrega un hallazgo reparable, lo encontrado se puede rehacer.
  - Cómo se comprobaría: **por propiedad**. Se generan encontrados que no se pueden rehacer y se comprueba que ninguno sale reparable.
  - En Lean: ley `ModuloHallazgos.Cumple.solo_rehacible`, `Hallazgos.lean`.
- **HAL-4.** Para toda política y todo lo encontrado que no cae en HAL-2 ni en HAL-3, la clase y el texto del hallazgo son los que dice la política.
  - Cómo se comprobaría: **por propiedad**. Se generan políticas y encontrados fuera de los dos límites y se compara con lo que la política dice.
  - En Lean: ley `ModuloHallazgos.Cumple.sigue_politica`, `Hallazgos.lean`.

Juntar:

- **HAL-5.** Para toda lista de informes, los resultados que juntar entrega son los de cada informe, en el mismo orden. Una operación que se hizo sigue hecha aunque otra haya fallado.
  - Cómo se comprobaría: **por propiedad**. Se generan informes y se comparan los resultados uno a uno.
  - En Lean: ley `ModuloHallazgos.Cumple.juntar_resultados` y teorema `ModuloHallazgos.la_falla_de_otra_no_cambia_el_resultado`, `Hallazgos.lean`.
- **HAL-6.** Para toda lista de informes, un hallazgo está en lo que juntar entrega si y solo si está en alguno de los informes.
  - Cómo se comprobaría: **por propiedad**. Se compara el conjunto de hallazgos.
  - En Lean: ley `ModuloHallazgos.Cumple.juntar_hallazgos`, `Hallazgos.lean`.

Frena:

- **HAL-7.** Para toda lista de hallazgos, frena contesta sí si y solo si hay al menos un error. Hallazgos sin ningún error no frenan; un error frena aunque esté rodeado de esperados.
  - Cómo se comprobaría: **por propiedad**. Se generan listas con y sin errores.
  - En Lean: ley `ModuloHallazgos.Cumple.frena_fiel`; teoremas `ModuloHallazgos.sin_error_no_frena` y `un_error_frena`, `Hallazgos.lean`.
- **HAL-8.** Para dos listas de hallazgos, frena de las dos juntas es sí si y solo si frena de alguna es sí. No depende del orden ni de cómo se agrupen.
  - Cómo se comprobaría: **por propiedad**. Se parten y se reordenan listas. Sale de HAL-7.
  - En Lean: teorema `ModuloHallazgos.frena_junta`, `Hallazgos.lean`.
- **HAL-9.** Para toda política y toda lista de encontrados con origen "estado de afuera", frena de sus hallazgos clasificados es no.
  - Cómo se comprobaría: **por propiedad**. Con cualquier política, también la que llama error a todo. Sale de HAL-2 y HAL-7.
  - En Lean: teorema `ModuloHallazgos.afuera_nunca_frena`, `Hallazgos.lean`.

Atender:

- **HAL-10.** Para todo hallazgo reparable y todo arreglo que sirve, atender entrega el estado arreglado y el hallazgo como esperado, con lo que el arreglo dice haber hecho.
  - Cómo se comprobaría: **por propiedad**. Se arma un estado con un problema de caché y un arreglo que lo quita.
  - En Lean: ley `ModuloHallazgos.Cumple.atender_repara`, `Hallazgos.lean`.
- **HAL-11.** Para todo hallazgo reparable y todo arreglo que no sirve (falló, el problema sigue, o tocó algo que no es caché), atender entrega el estado igual y el hallazgo como error, con cómo se repara a mano.
  - Cómo se comprobaría: **por propiedad**. Se arman los tres arreglos malos y se compara el estado antes y después.
  - En Lean: ley `ModuloHallazgos.Cumple.atender_falla`, `Hallazgos.lean`.
- **HAL-12.** Para todo hallazgo que no es reparable, atender entrega el estado y el hallazgo iguales.
  - Cómo se comprobaría: **por propiedad**. Se atienden esperados y errores.
  - En Lean: ley `ModuloHallazgos.Cumple.atender_solo_reparables`, `Hallazgos.lean`.
- **HAL-13.** Para todo hallazgo, el que atender entrega tiene el mismo código, sujeto, origen, qué pasó y lo no mirado. (Antes decía solo código, sujeto y origen. Cambió porque así una implementación podía borrar "qué pasó" o "lo no mirado".)
  - Cómo se comprobaría: **por propiedad**. Se comparan los cinco datos.
  - En Lean: ley `ModuloHallazgos.Cumple.atender_conserva`, `Hallazgos.lean`.
- **HAL-14.** Para todo hallazgo reparable, el que atender entrega no es reparable: es esperado y dice qué se arregló, o es error, dice cómo se repara a mano y el estado quedó igual.
  - Cómo se comprobaría: **por propiedad**. Sale de HAL-10 y HAL-11.
  - En Lean: teorema `ModuloHallazgos.atendido_queda_resuelto`, `Hallazgos.lean`.
- **HAL-15.** Para todo arreglo, sirva o no, lo que no es caché queda igual después de atender.
  - Cómo se comprobaría: **por propiedad**. Se pasa un arreglo que toca algo declarado y se compara lo que no es caché antes y después. Sale de HAL-10, HAL-11 y HAL-12.
  - En Lean: teorema `ModuloHallazgos.atender_no_toca_lo_firme`, `Hallazgos.lean`.
- **HAL-16.** Para todo hallazgo reparable, si atender no lo entrega como error, la comprobación del arreglo ya no encuentra el problema en el estado que quedó.
  - Cómo se comprobaría: **por propiedad**. Se atiende y se corre de nuevo la comprobación. Sale de HAL-10 y HAL-11.
  - En Lean: teorema `ModuloHallazgos.atendido_no_vuelve`, `Hallazgos.lean`.

El hallazgo:

- **HAL-17.** Para todo hallazgo de clase error, el texto de cómo se repara no está vacío. Para todo hallazgo reparable, el texto de cómo se repara a mano no está vacío.
  - Cómo se comprobaría: **por propiedad**. Se revisa el texto de todo hallazgo que sale de cualquier operación.
  - En Lean: por la forma de la operación. No se puede armar un error ni un reparable sin ese texto, y el texto no puede ser vacío (`Detalle`, `TextoLleno`). Eso no dice nada de un motor real.

### Para cualquier módulo que informa con este vocabulario

Estos no hablan de las cuatro operaciones. Hablan de toda operación de cualquier módulo que
entrega un informe.

- **HAL-18.** Para toda operación de cualquier módulo que informa con este vocabulario, si el informe dice "no se hizo" trae al menos un hallazgo que dice por qué, de cualquier clase; y si trae un error, dice "no se hizo". (Antes decía "no se hizo si y solo si trae al menos un error". Cambió porque un choque al editar es "no se hizo" por cómo están las cosas afuera, y eso nunca es un error por HAL-2: no se podían cumplir los dos.)
  - Cómo se comprobaría: **por propiedad**. Se revisa cada informe que sale de cada operación, también los de "no se hizo" por algo de afuera.
  - En Lean: ley `Informe.Bien` (`no_callado`, `error_detiene`), `Hallazgos.lean`. Se le exige a quien informa. Ningún contrato de otro módulo la toma todavía.
- **HAL-19.** Para toda operación de cualquier módulo que informa con este vocabulario, si el informe no dice "se hizo", el estado queda como estaba.
  - Cómo se comprobaría: **por comparación**. Se compara el estado antes y después de cada operación que no dijo "se hizo".
  - En Lean: ley `Informada.Honesta` (`informa_bien`, `todo_o_nada`), `Hallazgos.lean`. Se le exige a quien informa.
- **HAL-20.** Para toda operación que cumple HAL-18 y HAL-19: si su informe trae un error, el estado queda igual; y si el estado cambió, el informe dice "se hizo" y no trae ningún error.
  - Cómo se comprobaría: **por comparación**. Se compara el estado antes y después, y se mira el informe. Sale de HAL-18 y HAL-19.
  - En Lean: teoremas `error_no_cambia` y `cambio_es_sin_error`, `Hallazgos.lean`.
- **HAL-21.** Para toda lista de informes, frena de los hallazgos juntos es sí si y solo si algún informe trae un error. Si además cumplen HAL-18, entonces frenar quiere decir que alguna operación no se hizo. (Antes decía "si y solo si alguna operación no se hizo". Cambió porque una operación puede no hacerse sin traer un error, por HAL-18.)
  - Cómo se comprobaría: **por propiedad**. Se generan informes bien hechos y se juntan. Sale de HAL-6, HAL-7 y HAL-18.
  - En Lean: teoremas `ModuloHallazgos.frena_sii_alguna_con_error` y `ModuloHallazgos.frena_es_que_alguna_no_se_hizo`, `Hallazgos.lean`.
- **HAL-22.** Para toda lectura de cualquier módulo que informa con este vocabulario, todo lo que el alcance dice que faltó tiene un hallazgo (o un aviso, si aún no está clasificado) que lo explica.
  - Cómo se comprobaría: **por propiedad**. Se revisa cada informe de lectura.
  - En Lean: leyes `InformeDeLectura.Bien.explicado` (con hallazgos) y `Mirada.Bien.explicado` (con avisos), `Hallazgos.lean`. Se le exige a quien informa.
- **HAL-23.** Para toda lectura de cualquier módulo que informa con este vocabulario, si un hallazgo dejó algo sin mirar, la respuesta no dice que miró todo.
  - Cómo se comprobaría: **por propiedad**. Se revisa cada informe de lectura.
  - En Lean: leyes `InformeDeLectura.Bien.limitado` y `Mirada.Bien.limitado`, `Hallazgos.lean`. Se le exige a quien informa.
- **HAL-24.** Para dos lecturas que cumplen HAL-22 y HAL-23, la lectura que junta sus alcances y sus hallazgos también los cumple, y no pierde nada de lo que faltó en cada una.
  - Cómo se comprobaría: **por propiedad**. Se generan dos informes de lectura bien hechos y se juntan.
  - En Lean: teoremas `junta_bien` y `faltantes_junta`, `Hallazgos.lean`.
- **HAL-25.** Para toda lectura que cumple HAL-22 y no trae ningún hallazgo que deje algo sin mirar, el alcance no dice que faltó algo.
  - Cómo se comprobaría: **por propiedad**. Sale de HAL-22.
  - En Lean: teorema `sin_limites_no_falta_nada`, `Hallazgos.lean`.

### Del vocabulario base, los avisos y exponer

- **HAL-29.** Para todo reporte que una operación de un módulo entrega: todo aviso dice qué pasó (texto no vacío), y si el resultado es "no se hizo" trae al menos un aviso.
  - Cómo se comprobaría: **por propiedad**. Se revisa el reporte de cada operación de cada módulo que informa con avisos, también las que no se hicieron.
  - En Lean: ley `Reporte.Bien` (`con_texto`, `no_callado`); teoremas `Reporte.hecho_bien`, `Reporte.noHaciaFalta_bien` y `Reporte.noSeHizo_bien`, `Hallazgos.lean`. Se le exige a quien informa.
- **HAL-30.** Para todo puerto que contestó "no pude" con un motivo cualquiera, el aviso de falla que se arma dice qué pasó (texto no vacío, con el motivo) y viene de "falla".
  - Cómo se comprobaría: **por propiedad**. Se arman avisos de falla con motivos generados, también con el motivo vacío.
  - En Lean: teorema `Aviso.falla_dice`, `Hallazgos.lean`.
- **HAL-31.** Para toda lectura de un módulo, la mirada cumple HAL-22 y HAL-23 con sus avisos: lo que el alcance dice que faltó tiene un aviso que dice qué quedó sin mirar, y si un aviso dejó algo sin mirar la respuesta no dice "todo".
  - Cómo se comprobaría: **por propiedad**. Se revisa la mirada de cada lectura.
  - En Lean: ley `Mirada.Bien` (`explicado`, `limitado`), `Hallazgos.lean`. Se le exige a quien lee.
- **HAL-32.** Para toda respuesta, si a cada cosa que su alcance dice que faltó se le arma un aviso, la mirada que resulta cumple HAL-31 y conserva la respuesta tal cual.
  - Cómo se comprobaría: **por propiedad**. Se generan respuestas con alcance todo, parte y nada.
  - En Lean: teorema `Mirada.de_bien`, `Hallazgos.lean`.
- **HAL-33.** Para toda lectura de un solo valor, si no se pudo mirar, trae al menos un aviso que dice por qué. Una lectura sin avisos es una lectura que vio.
  - Cómo se comprobaría: **por propiedad**. Se revisa cada lectura de un solo valor que dice "no se pudo mirar". En el modelo no se puede armar sin aviso, y eso no dice nada de un motor real.
  - En Lean: por la forma de la operación (`Vista.noSeMiro` pide un aviso) y teorema `Vista.sin_aviso_es_visto`, `Hallazgos.lean`.
- **HAL-34.** Para toda lectura de un solo valor, vista como mirada: si vio, la respuesta trae ese valor con alcance "todo" y ningún aviso; si no se pudo mirar, no trae nada hallado, el alcance es "nada" y cada aviso dice qué dejó sin mirar. La mirada cumple HAL-31.
  - Cómo se comprobaría: **por propiedad**. Se generan lecturas que vieron y que no se pudieron mirar.
  - En Lean: teorema `Vista.mirada_bien`, `Hallazgos.lean`.
- **HAL-35.** Para toda respuesta, honesta respecto de lo que se preguntó quiere decir tres cosas: todo lo hallado cumple lo preguntado; si dice "todo", todo lo que cumple lo preguntado está hallado; si dice "nada", no hay nada hallado.
  - Cómo se comprobaría: **por comparación**. Se corre la pregunta en un modelo de referencia que sabe qué cumple lo preguntado, y se compara con lo hallado y el alcance.
  - En Lean: ley (definición del modelo) `Respuesta.Honesta` (`no_inventa`, `todo_es_todo`, `nada_es_nada`), `Hallazgos.lean`. Es la única definición de "honesta" o "fiel" del kernel.
- **HAL-36.** Para dos alcances, el cruce dice "todo" si y solo si los dos dicen "todo"; si alguno dice "nada", el cruce dice "nada"; y la clase del cruce no depende del orden.
  - Cómo se comprobaría: **por propiedad**. Se generan pares de alcances y se cruzan en los dos órdenes.
  - En Lean: teoremas `junta_todo`, `junta_nada` y `junta_no_depende_del_orden`, `Hallazgos.lean`.
- **HAL-37.** Para toda operación que reporta bien (HAL-29) y que deja el estado igual cuando no dice "se hizo", expuesta con cualquier política, el informe que entrega cumple HAL-18 y la operación cumple HAL-19.
  - Cómo se comprobaría: **por comparación**. Se expone una operación con distintas políticas, también la que llama error a todo, y se compara el estado antes y después.
  - En Lean: teorema `ModuloHallazgos.exponer_honesta`, `Hallazgos.lean`.
- **HAL-38.** Para toda operación expuesta con una política, si alguno de los avisos clasificados queda como error, la operación no se hace y el estado queda igual.
  - Cómo se comprobaría: **por comparación**. Se expone una operación que cambia el estado con una política que llama error a uno de sus avisos, y se compara el estado.
  - En Lean: por la forma de la operación (`ModuloHallazgos.exponer` devuelve el estado de entrada si frena). Eso no dice nada de un motor real; lo respalda `exponer_honesta` en el caso que importa.
- **HAL-39.** Para toda política y todo lo encontrado, cuando un límite (HAL-2 o HAL-3) corrige a la política, la clase que queda está fijada: lo que viene de afuera queda "esperado", y lo que la política llamó reparable y no se puede rehacer queda "error", con el texto que la política dio.
  - Cómo se comprobaría: **por propiedad**. Se generan políticas y encontrados que caen en cada límite y se compara la clase y el texto.
  - En Lean: ley `ModuloHallazgos.Cumple.con_limites`; teoremas `ModuloHallazgos.esconder_lo_roto_no_cumple` y `reparar_lo_de_afuera_no_cumple`, `Hallazgos.lean`.
- **HAL-40.** Hay una sola lectura de tres casos y una sola escritura en el kernel. Los módulos que leen o escriben afuera las toman de este módulo y no definen otras.
  - Cómo se comprobaría: **no se puede con un test**. Es una condición sobre qué definiciones hay en el spec. Se revisa buscando otra lectura de tres casos.
  - En Lean: por la forma de la operación. `Lectura` y `Escritura` están definidas solo en `Hallazgos.lean`; `Puertos.lean` las toma de ahí.

### Lo que el módulo no hace nunca

- **HAL-26.** Ninguna operación guarda nada ni habla con afuera: con la misma entrada, clasificar, juntar, frena y atender entregan lo mismo.
  - Cómo se comprobaría: **por propiedad**. Se llama dos veces con la misma entrada y se compara. Además, por comparación, el disco y el store se ven igual antes y después.
  - En Lean: por la forma de la operación. Las cuatro son funciones de su entrada: no reciben ni devuelven un afuera. Eso no dice nada de un motor real.
- **HAL-27.** Ninguna operación recibe ni entrega nodos, relaciones ni hechos del grafo.
  - Cómo se comprobaría: **no se puede con un test**. Es una condición sobre la forma de la interfaz.
  - En Lean: por la forma de la operación. El archivo no usa ningún otro: el alcance y la respuesta los define él mismo.
- **HAL-28.** Ninguna operación trae una lista de estados: clasificar sirve con cualquier conjunto de estados que una política nombre.
  - Cómo se comprobaría: **no se puede con un test**. Habla de todos los conjuntos de estados posibles. Un test prueba algunos.
  - En Lean: por la forma de la operación. Los estados son un parámetro de la política.

## Implementaciones que no cumplen

- La que devuelve siempre el mismo hallazgo: HAL-1.
- La que obedece a una política que llama error a un archivo modificado: HAL-2.
- La que deja arreglar solo algo declarado u observado: HAL-3.
- La que no mira la política y dice que todo es esperado, para no frenar nunca; la que cambia
  el texto de cómo se repara: HAL-4.
- La que contesta "esperado" donde la política decía reparable y lo encontrado no se puede
  rehacer (esconde algo roto); la que vuelve reparable lo que viene de afuera: HAL-39.
- La que marca todo como fallido porque una operación falló: HAL-5.
- La que se queda con los hallazgos del primer informe y tapa los demás: HAL-6.
- La que nunca frena; la que frena por un esperado: HAL-7.
- La que dice que arregló y no hace nada; la que arregla y no lo dice: HAL-10.
- La que deja el estado a medio arreglar; la que acepta un arreglo que tocó algo que no es
  caché; la que calla que falló: HAL-11, HAL-15.
- La que al atender borra "qué pasó" o "lo no mirado": HAL-13.
- La que "arregla" un error o un esperado: HAL-12.
- La operación que no se hizo y no dice por qué: HAL-18, HAL-29.
- La que expone una operación y deja pasar un error sin detenerla: HAL-37, HAL-38.
- La operación que cambia algo y dice que no se hizo: HAL-19.
- La lectura que dice que miró todo cuando un store enlazado no estaba: HAL-23.
- La lectura que dice "faltó tal cosa" sin motivo: HAL-22, HAL-31.
- La lectura que dice "no se pudo mirar" sin decir por qué: HAL-33.
- La respuesta que dice "todo" y se le escapó algo, o inventa algo: HAL-35.

Lo que estos invariantes no ven: una operación que dice "se hizo" y no hizo lo que debía. Eso
lo fija el contrato de cada módulo (en Grafo, GRA-2).

## Decisiones pendientes

La primera no está en `docs/spec/lean/README.md`.

- **El origen y el piso.** Propuesta del coordinador (2026-11-30), sin aprobar. Mientras tanto
  el spec eligió que todo hallazgo lleve su origen, y que lo que viene del estado de afuera
  nunca sea error. Sale de la frase de JP: "que haya un archivo modificado o no trackeado NUNCA
  debería impedir un merge o un test", y del principio 3: afuera las cosas se mueven y
  desaparecen sin pedir permiso, y eso es normal. Fija el piso sin poner nombres de estados en
  el núcleo. Afecta a HAL-1, HAL-2, HAL-4, HAL-9 y HAL-13.

Fijadas así en esta etapa, las confirma JP:

- **Qué clase queda cuando un límite corrige a la política.** Antes era una decisión pendiente
  y el spec solo decía qué no podía ser. Ahora está fijado (HAL-39): lo que viene de afuera
  queda "esperado", y lo que la política llamó reparable y no se puede rehacer queda "error".
  Sin esto una implementación podía esconder algo roto. Afecta a HAL-2, HAL-3, HAL-4 y HAL-39.
- **Un "no se hizo" no siempre trae un error.** Antes HAL-18 exigía un error. Ahora exige un
  hallazgo que diga por qué, de cualquier clase, porque un choque al editar es "no se hizo" por
  cómo están las cosas afuera y eso nunca es error. Un error sigue deteniendo la operación.
  Afecta a HAL-18 y HAL-21.

## Abierto

- **Dónde se registran los hallazgos.** `docs/spec/mecanismos/estado-y-git.md` dice que un
  estado esperado "se registra". No dice dónde, ni con qué autor (principio 6). Si se
  registran en el grafo, lo hace quien use este módulo.
- **Quién dice que algo se puede rehacer.** Hoy lo dice quien lo encontró. Podría salir del
  grafo: lo calculado se puede rehacer, lo declarado y lo observado no.
- **Si el texto de cómo se repara sirve.** HAL-17 dice que no está vacío. Que sirva no se
  puede probar.
- **Qué pasa si el problema ya no está al atender.** El contrato no lo distingue.
- **Los "porque" de un alcance "nada".** Aquí se tratan igual que lo que faltó en un alcance
  "parte": cada uno necesita un hallazgo que lo explique.
- **Un error dentro de una lectura.** Un documento que no se puede leer deja algo sin mirar.
  No se fijó que todo error de lectura tenga que decir qué dejó sin mirar.
- **Usos obsoletos** (el "warning" del código de hoy). No están en el spec y no se
  incluyeron.
- **La política misma**: dónde se declara y con qué forma. Es de la administración del store.
- **Qué módulos informan con este vocabulario.** HAL-18 a HAL-25 y HAL-29 a HAL-34 se le
  exigen a quien informa. Según el Lean, evaluar una condición (Consulta), el estado de un nodo
  (Sostén), comprobar (Anclaje) y editar (Proyección) usan la lectura de un solo valor. Qué
  módulos más entregan un reporte o una mirada no está dicho.
- **Informe de lectura y mirada.** El informe de lectura (con hallazgos ya clasificados) y la
  mirada (con avisos) tienen las mismas dos leyes. No está dicho si uno se puede definir desde
  el otro.
- **El aviso no es reparable.** Un aviso nunca dice que se puede rehacer, así que expuesto con
  una política que lo llama reparable queda "error" (o "esperado", si viene de afuera). No está
  dicho si algún aviso debería poder ser reparable.
- **El estado de un aviso es su código.** La política se busca por el código del aviso. No está
  dicho si el código y el estado deberían ser dos cosas.
