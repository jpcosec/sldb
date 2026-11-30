# Módulo Errores y hallazgos

Estado: borrador, sin aprobar. Fecha: 2026-11-30. Es el spec del módulo, no del código de hoy.
Una forma de comprobarlo está en `docs/spec/lean/SldbSpec/Modulos/Hallazgos.lean`.

## Qué hace

Es el lenguaje común con que cualquier módulo dice que algo no se hizo o que algo no calza.

Fija cuatro cosas:

1. Todo hallazgo tiene una clase: esperado, reparable o error.
2. Lo esperable nunca frena. Un error dice cómo se repara.
3. Una operación que no se hizo lo dice, y no queda a medias.
4. Una lectura que no miró todo lo dice, y dice por qué.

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

## Entradas y salidas

| Operación | Recibe | Entrega | Qué cambia |
|---|---|---|---|
| clasificar | la política del store; lo encontrado (estado, origen, si se puede rehacer, código, sujeto, qué pasó, lo no mirado) | un hallazgo con su clase | nada |
| juntar | los informes de varias operaciones | el resultado de cada una, en orden, y todos los hallazgos | nada |
| frena | unos hallazgos | sí o no | nada |
| atender | qué parte del estado no es caché; un arreglo; un hallazgo; el estado | el estado arreglado y el hallazgo como esperado; o el estado igual y el hallazgo como error; o el estado y el hallazgo iguales, si el hallazgo no era reparable | la caché del estado que le pasan, y solo si el arreglo sirve |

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
| no se hizo | no cumplió su condición, o encontró un error |

### El informe de una lectura

Una respuesta, con su alcance (todo, una parte, nada), más sus hallazgos. El alcance y la
respuesta son los del principio 8, ya definidos en el spec general.

## Qué necesita de otros

| De quién | Qué necesita | Qué da por cumplido |
|---|---|---|
| Ningún módulo del kernel | nada | nada |
| El spec general, principio 8 | las definiciones de alcance y de respuesta | nada: son definiciones, no un contrato |
| La política del store | qué clase tiene cada estado. Llega como dato | no está dicho de qué módulo es. Dónde se declara y con qué forma es de la administración del store, que está fuera del kernel |
| Quien encontró el problema | el arreglo, y si lo encontrado se puede rehacer | nada: atender no confía en el arreglo (HAL-15) |
| Quien llama a atender | qué parte del estado no es caché | no está dicho quién lo define |

## Invariantes

En `En Lean:` los nombres son de `Hallazgos.lean`. El contrato del módulo es
`ModuloHallazgos.Cumple`.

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
- **HAL-13.** Para todo hallazgo, el que atender entrega tiene el mismo código, sujeto y origen.
  - Cómo se comprobaría: **por propiedad**. Se comparan los tres datos.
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

- **HAL-18.** Para toda operación de cualquier módulo que informa con este vocabulario, el informe dice "no se hizo" si y solo si trae al menos un error.
  - Cómo se comprobaría: **por propiedad**. Se revisa cada informe que sale de cada operación.
  - En Lean: ley `Informe.Bien` (`no_callado`, `error_detiene`), `Hallazgos.lean`. Se le exige a quien informa. Ningún contrato de otro módulo la toma todavía.
- **HAL-19.** Para toda operación de cualquier módulo que informa con este vocabulario, si el informe no dice "se hizo", el estado queda como estaba.
  - Cómo se comprobaría: **por comparación**. Se compara el estado antes y después de cada operación que no dijo "se hizo".
  - En Lean: ley `Informada.Honesta` (`informa_bien`, `todo_o_nada`), `Hallazgos.lean`. Se le exige a quien informa.
- **HAL-20.** Para toda operación que cumple HAL-18 y HAL-19: si su informe trae un error, el estado queda igual; y si el estado cambió, el informe dice "se hizo" y no trae ningún error.
  - Cómo se comprobaría: **por comparación**. Se compara el estado antes y después, y se mira el informe. Sale de HAL-18 y HAL-19.
  - En Lean: teoremas `error_no_cambia` y `cambio_es_sin_error`, `Hallazgos.lean`.
- **HAL-21.** Para toda lista de informes que cumplen HAL-18, frena de los hallazgos juntos es sí si y solo si alguna operación no se hizo.
  - Cómo se comprobaría: **por propiedad**. Se generan informes bien hechos y se juntan. Sale de HAL-6, HAL-7 y HAL-18.
  - En Lean: teorema `ModuloHallazgos.frena_sii_alguna_no_se_hizo`, `Hallazgos.lean`.
- **HAL-22.** Para toda lectura de cualquier módulo que informa con este vocabulario, todo lo que el alcance dice que faltó tiene un hallazgo que lo explica.
  - Cómo se comprobaría: **por propiedad**. Se revisa cada informe de lectura.
  - En Lean: ley `InformeDeLectura.Bien.explicado`, `Hallazgos.lean`. Se le exige a quien informa.
- **HAL-23.** Para toda lectura de cualquier módulo que informa con este vocabulario, si un hallazgo dejó algo sin mirar, la respuesta no dice que miró todo.
  - Cómo se comprobaría: **por propiedad**. Se revisa cada informe de lectura.
  - En Lean: ley `InformeDeLectura.Bien.limitado`, `Hallazgos.lean`. Se le exige a quien informa.
- **HAL-24.** Para dos lecturas que cumplen HAL-22 y HAL-23, la lectura que junta sus alcances y sus hallazgos también los cumple, y no pierde nada de lo que faltó en cada una.
  - Cómo se comprobaría: **por propiedad**. Se generan dos informes de lectura bien hechos y se juntan.
  - En Lean: teoremas `junta_bien` y `faltantes_junta`, `Hallazgos.lean`.
- **HAL-25.** Para toda lectura que cumple HAL-22 y no trae ningún hallazgo que deje algo sin mirar, el alcance no dice que faltó algo.
  - Cómo se comprobaría: **por propiedad**. Sale de HAL-22.
  - En Lean: teorema `sin_limites_no_falta_nada`, `Hallazgos.lean`.

### Lo que el módulo no hace nunca

- **HAL-26.** Ninguna operación guarda nada ni habla con afuera: con la misma entrada, clasificar, juntar, frena y atender entregan lo mismo.
  - Cómo se comprobaría: **por propiedad**. Se llama dos veces con la misma entrada y se compara. Además, por comparación, el disco y el store se ven igual antes y después.
  - En Lean: por la forma de la operación. Las cuatro son funciones de su entrada: no reciben ni devuelven un afuera. Eso no dice nada de un motor real.
- **HAL-27.** Ninguna operación recibe ni entrega nodos, relaciones ni hechos del grafo.
  - Cómo se comprobaría: **no se puede con un test**. Es una condición sobre la forma de la interfaz.
  - En Lean: por la forma de la operación. El contrato solo usa del spec general el alcance y la respuesta.
- **HAL-28.** Ninguna operación trae una lista de estados: clasificar sirve con cualquier conjunto de estados que una política nombre.
  - Cómo se comprobaría: **no se puede con un test**. Habla de todos los conjuntos de estados posibles. Un test prueba algunos.
  - En Lean: por la forma de la operación. Los estados son un parámetro de la política.

## Implementaciones que no cumplen

- La que devuelve siempre el mismo hallazgo: HAL-1.
- La que obedece a una política que llama error a un archivo modificado: HAL-2.
- La que deja arreglar solo algo declarado u observado: HAL-3.
- La que no mira la política y dice que todo es esperado, para no frenar nunca; la que cambia
  el texto de cómo se repara: HAL-4.
- La que marca todo como fallido porque una operación falló: HAL-5.
- La que se queda con los hallazgos del primer informe y tapa los demás: HAL-6.
- La que nunca frena; la que frena por un esperado: HAL-7.
- La que dice que arregló y no hace nada; la que arregla y no lo dice: HAL-10.
- La que deja el estado a medio arreglar; la que acepta un arreglo que tocó algo que no es
  caché; la que calla que falló: HAL-11, HAL-15.
- La que "arregla" un error o un esperado: HAL-12.
- La operación que no se hizo y no dice por qué: HAL-18.
- La operación que cambia algo y dice que no se hizo: HAL-19.
- La lectura que dice que miró todo cuando un store enlazado no estaba: HAL-23.
- La lectura que dice "faltó tal cosa" sin motivo: HAL-22.

Lo que estos invariantes no ven: una operación que dice "se hizo" y no hizo lo que debía. Eso
lo fija el contrato de cada módulo (en Grafo, GRA-2).

## Decisiones pendientes

Ninguna de las dos está en `docs/spec/lean/README.md`.

- **El origen y el piso.** Propuesta del coordinador (2026-11-30), sin aprobar. Mientras tanto
  el spec eligió que todo hallazgo lleve su origen, y que lo que viene del estado de afuera
  nunca sea error. Sale de la frase de JP: "que haya un archivo modificado o no trackeado NUNCA
  debería impedir un merge o un test", y del principio 3: afuera las cosas se mueven y
  desaparecen sin pedir permiso, y eso es normal. Fija el piso sin poner nombres de estados en
  el núcleo. Afecta a HAL-1, HAL-2, HAL-4, HAL-9 y HAL-13.
- **Qué clase queda cuando un límite corrige a la política.** Mientras tanto el spec solo dice
  qué no puede ser. El modelo de referencia deja "esperado" lo que viene de afuera, y "error"
  lo que la política llamó reparable y no se puede rehacer. Afecta a HAL-2, HAL-3 y HAL-4.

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
- **Atender y "qué pasó", "lo no mirado".** El texto anterior decía que atender "no cambia de
  qué se habla". Clasificar conserva cinco datos (HAL-1). Atender conserva tres (HAL-13): no
  está dicho que conserve "qué pasó" ni "lo no mirado".
- **Qué módulos informan con este vocabulario.** HAL-18 a HAL-25 se le exigen a quien informa.
  Ningún otro módulo del kernel declara hoy que sus operaciones entregan un informe.
