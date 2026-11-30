# Módulo Puertos

Estado: borrador, sin aprobar. Fecha: 2026-11-30. Es el spec del módulo, no del código de hoy.
Una forma de comprobarlo está en `docs/spec/lean/SldbSpec/Modulos/Puertos.lean`.

## Qué hace

Es el único lugar que habla con lo que no es sldb. Tiene una interfaz por cada cosa de afuera:
el disco, git, el motor de base de datos, el analizador de sintaxis (tree-sitter), el reloj y
la fuente de identidades.

Sale del principio 3: hay un adentro y un afuera. Qué dice hoy un archivo lo dice el archivo.
Puertos es por donde se le pregunta.

## Qué no hace

- No decide nada. Contesta lo que hay afuera y nada más.
- No conoce nodos, relaciones, hechos ni árboles. Lo que el analizador de sintaxis entrega es
  un dato de afuera, sin identidad. No es un nodo ni un árbol del módulo Árboles.
- No dice si algo es grave. Contesta "hay esto", "no hay" o "no pude". Clasificar eso como
  esperado, reparable o error es de quien llama, con Errores y hallazgos.
- No calcula huellas ni normaliza texto. Eso es cálculo: no habla con nada de afuera.
- No escribe en git. El driver de merge y los commits son de una librería.

## Entradas y salidas

Son seis puertos y doce operaciones. El puerto va adelante en el nombre.

| Operación | Recibe | Entrega | Qué cambia |
|---|---|---|---|
| disco: leer | ruta | el contenido, "no hay", o "no pude" con el motivo | nada |
| disco: escribir | ruta, contenido | "listo", o "no pude" con el motivo | el archivo de esa ruta. Nada si contestó "no pude" |
| motor: leer | clave | el valor, "no hay", o "no pude" con el motivo | nada |
| motor: guardar | clave, valor | "listo", o "no pude" con el motivo | el valor de esa clave en la base. Nada si contestó "no pude" |
| motor: listar | nada | las claves que tienen valor, o "no pude" con el motivo | nada |
| git: commit actual | nada | el commit; "no hay" si el repositorio no tiene commits; o "no pude" | nada |
| git: contenido en un commit | commit, ruta | el contenido; "no hay" si el archivo no está en ese commit; o "no pude" (también si git no conoce el commit) | nada |
| git: qué cambió | dos commits | las rutas que no dicen lo mismo en los dos; o "no pude" (también si git no conoce alguno) | nada |
| git: estado de un archivo | ruta | limpio, modificado, sin versionar o ignorado; "no hay" si git no sabe nada de la ruta; o "no pude" | nada |
| sintaxis: analizar | lenguaje, texto | las partes del texto; o "no pude" si no hay gramática para ese lenguaje | nada |
| reloj: ahora | nada | un instante | el reloj: ese instante ya no se vuelve a entregar |
| identidades: nueva | nada | una identidad que nunca se entregó en ese store | la lista de identidades entregadas en ese store |

### Las respuestas

Toda lectura contesta una de tres cosas: **hay esto**, **no hay**, o **no pude** (con el
motivo). Toda escritura contesta **listo** o **no pude** (con el motivo). Estas dos respuestas
no son de este módulo: son el vocabulario base del kernel, que define Errores y hallazgos.
Puertos las usa tal cual.

### El afuera de cada puerto

Cada puerto tiene su propio afuera. Es lo que un test prepara y contra lo que se compara.

- Disco: qué contenido tiene cada ruta, y en qué rutas no se puede escribir y por qué.
- Motor: pares de clave y valor, y si el motor no responde y por qué. Es lo mínimo.
- Git: si se le puede preguntar, cuál es el commit actual, qué archivos tiene cada commit
  conocido y en qué estado está cada ruta. Solo se le pregunta.
- Sintaxis: qué gramáticas están instaladas.
- Reloj: un piso, por debajo de todos los instantes que se van a entregar.
- Identidades: las que ya se entregaron en ese store.

### Una parte

Lo que el analizador entrega por cada parte: su tipo, dónde empieza, dónde termina y cuál
parte la contiene.

## Qué necesita de otros

| De quién | Qué necesita | Qué da por cumplido |
|---|---|---|
| Ningún otro módulo | nada | nada |
| Errores y hallazgos | solo el vocabulario base: la lectura de tres casos y la escritura de dos. No necesita nada de hallazgos, clases ni políticas | nada. `docs/spec/mecanismos/modulos.md` dice a la vez que Puertos no depende de nada y que el vocabulario de errores lo usan todos. Aquí se resuelve así: Puertos toma de ahí solo la lectura y la escritura, y no las define (antes tenía las suyas) |
| El afuera (no es un módulo) | el disco, git, el motor de base de datos, tree-sitter | no está dicho qué se exige de cada uno |

## Invariantes

En `En Lean:` los nombres son de `Puertos.lean`, salvo `Lectura` y `Escritura`, que son de
`Hallazgos.lean`. Cada puerto tiene su contrato:
`PuertoDisco.Cumple`, `PuertoMotor.Cumple`, `PuertoGit.Cumple`, `PuertoSintaxis.Cumple`,
`PuertoReloj.Cumple`, `PuertoIdentidades.Cumple`.

### De cada operación

Disco:

- **PUE-1.** Para todo afuera y toda ruta, disco: leer contesta lo que el archivo tiene: su contenido, "no hay", o "no pude".
  - Cómo se comprobaría: **por comparación**. Se preparan archivos, se lee cada ruta con el puerto y con el modelo, y se compara.
  - En Lean: ley `PuertoDisco.Cumple.lee_lo_que_hay`, `Puertos.lean`.
- **PUE-2.** Para todo afuera, toda ruta y todo contenido, disco: escribir deja el afuera y contesta como el modelo: si en la ruta se puede escribir, el archivo queda con ese contenido y contesta "listo"; si no se puede, nada cambia y contesta "no pude" con el motivo.
  - Cómo se comprobaría: **por comparación**. Se escribe en el puerto y en el modelo, y se compara la respuesta y lo que después se lee.
  - En Lean: ley `PuertoDisco.Cumple.escribe_fiel`, `Puertos.lean`.
- **PUE-3.** Después de un disco: escribir que contestó "listo", leer esa ruta entrega ese contenido.
  - Cómo se comprobaría: **por propiedad**. Se generan rutas y contenidos, se escribe y se lee. Sale de PUE-1 y PUE-2.
  - En Lean: teorema `PuertoDisco.leer_tras_escribir`, `Puertos.lean`.
- **PUE-4.** Después de disco: escribir en una ruta, leer cualquier otra ruta entrega lo mismo que antes.
  - Cómo se comprobaría: **por propiedad**. Se lee otra ruta antes y después de escribir. Sale de PUE-1 y PUE-2.
  - En Lean: teorema `PuertoDisco.escribir_no_toca_otra`, `Puertos.lean`.
- **PUE-5.** Después de un disco: escribir que contestó "no pude", leer cualquier ruta entrega lo mismo que antes.
  - Cómo se comprobaría: **por propiedad**. Se prepara una ruta en que no se puede escribir, se intenta y se lee todo de nuevo. Sale de PUE-2.
  - En Lean: teorema `PuertoDisco.escritura_fallida_no_cambia`, `Puertos.lean`.
- **PUE-6.** Para todo afuera, disco: escribir contesta "no pude" si y solo si afuera no se puede escribir en esa ruta, y el motivo es el de afuera.
  - Cómo se comprobaría: **por comparación**. Hace falta saber qué niega el afuera: lo dice el modelo. Sale de PUE-2.
  - En Lean: teorema `PuertoDisco.falla_solo_si_afuera_niega`, `Puertos.lean`.

Motor:

- **PUE-7.** Para toda base y toda clave, motor: leer contesta el valor guardado bajo la clave, "no hay" si la clave no tiene valor, o "no pude" con el motivo si el motor no responde.
  - Cómo se comprobaría: **por comparación**. Se prepara una base, se lee cada clave en el puerto y en el modelo.
  - En Lean: leyes `PuertoMotor.Cumple.leer_fiel` y `leer_caido`, `Puertos.lean`.
- **PUE-8.** Para toda base, clave y valor, motor: guardar contesta "listo" y deja ese valor bajo esa clave sin tocar las demás; si el motor no responde, contesta "no pude" con el motivo y no cambia nada.
  - Cómo se comprobaría: **por comparación**. Se guarda en el puerto y en el modelo, y se compara la respuesta y la base.
  - En Lean: leyes `PuertoMotor.Cumple.guardar_fiel` y `guardar_caido`, `Puertos.lean`.
- **PUE-9.** Para toda base, motor: listar entrega justo las claves que tienen valor, en cualquier orden; si el motor no responde, contesta "no pude" con el motivo.
  - Cómo se comprobaría: **por comparación**. Se compara la lista, sin mirar el orden.
  - En Lean: leyes `PuertoMotor.Cumple.listar_fiel` y `listar_caido`, `Puertos.lean`.
- **PUE-10.** Después de un motor: guardar que contestó "listo", leer esa clave entrega ese valor.
  - Cómo se comprobaría: **por propiedad**. Se generan claves y valores, se guarda y se lee. Sale de PUE-7 y PUE-8.
  - En Lean: teorema `PuertoMotor.leer_tras_guardar`, `Puertos.lean`.
- **PUE-11.** Después de guardar dos veces bajo la misma clave, leer esa clave entrega el último valor.
  - Cómo se comprobaría: **por propiedad**. Sale de PUE-10.
  - En Lean: teorema `PuertoMotor.vale_lo_ultimo`, `Puertos.lean`.
- **PUE-12.** Después de motor: guardar una clave, leer cualquier otra clave entrega lo mismo que antes.
  - Cómo se comprobaría: **por propiedad**. Sale de PUE-7 y PUE-8.
  - En Lean: teorema `PuertoMotor.guardar_no_toca_otra`, `Puertos.lean`.
- **PUE-13.** Para toda base, una clave sale en motor: listar si y solo si motor: leer esa clave entrega un valor. Una clave recién guardada sale al listar.
  - Cómo se comprobaría: **por propiedad**. Se lista, y se lee cada clave listada y algunas que no. Sale de PUE-7 y PUE-9.
  - En Lean: teoremas `PuertoMotor.listar_y_leer` y `listar_tras_guardar`, `Puertos.lean`.

Git:

- **PUE-14.** Para todo afuera en que no se le puede preguntar a git, las cuatro operaciones de git contestan "no pude" con el motivo. Nunca "no hay" ni una lista vacía.
  - Cómo se comprobaría: **por propiedad**. Se prepara un afuera sin repositorio o sin git y se hacen las cuatro preguntas.
  - En Lean: ley `PuertoGit.Cumple.sin_git`, `Puertos.lean`.
- **PUE-15.** Para todo repositorio al que se le puede preguntar, git: commit actual entrega el commit actual, o "no hay" si el repositorio no tiene commits.
  - Cómo se comprobaría: **por comparación**. Se prepara un repositorio y se compara con el modelo.
  - En Lean: ley `PuertoGit.Cumple.cabeza_fiel`, `Puertos.lean`.
- **PUE-16.** Para todo commit que git conoce y toda ruta, git: contenido en un commit entrega el contenido del archivo en ese commit, o "no hay" si el archivo no está en él.
  - Cómo se comprobaría: **por comparación**. Se preparan commits con archivos conocidos.
  - En Lean: ley `PuertoGit.Cumple.enCommit_fiel`, `Puertos.lean`.
- **PUE-17.** Para todo commit que git no conoce, git: contenido en un commit y git: qué cambió contestan "no pude". Nunca "no hay" ni una lista vacía.
  - Cómo se comprobaría: **por propiedad**. Se pregunta por un commit inventado.
  - En Lean: leyes `PuertoGit.Cumple.enCommit_desconocido` y `cambiados_desconocido`, `Puertos.lean`.
- **PUE-18.** Para todo par de commits que git conoce, git: qué cambió entrega justo las rutas que no dicen lo mismo en los dos, en cualquier orden.
  - Cómo se comprobaría: **por comparación**. Se preparan dos commits y se compara la lista con el modelo.
  - En Lean: ley `PuertoGit.Cumple.cambiados_fiel`, `Puertos.lean`.
- **PUE-19.** Para todo repositorio al que se le puede preguntar y toda ruta, git: estado de un archivo entrega limpio, modificado, sin versionar o ignorado, o "no hay" si git no sabe nada de la ruta.
  - Cómo se comprobaría: **por comparación**. Se prepara un archivo en cada estado.
  - En Lean: ley `PuertoGit.Cumple.estado_fiel`, `Puertos.lean`.
- **PUE-20.** Para todo commit que git conoce, git: qué cambió entre ese commit y él mismo entrega una lista vacía.
  - Cómo se comprobaría: **por propiedad**. Sale de PUE-18.
  - En Lean: teorema `PuertoGit.mismo_commit_sin_cambios`, `Puertos.lean`.
- **PUE-21.** Si git: qué cambió entrega una lista y una ruta no está en ella, git: contenido en un commit entrega lo mismo para esa ruta en los dos commits.
  - Cómo se comprobaría: **por propiedad**. Se pregunta qué cambió y se lee en los dos commits cada ruta que no salió. Sale de PUE-16 y PUE-18.
  - En Lean: teorema `PuertoGit.no_cambiado_dice_lo_mismo`, `Puertos.lean`.

Sintaxis:

- **PUE-22.** Para todo lenguaje con gramática instalada y todo texto, sintaxis: analizar entrega las partes que esa gramática lee en ese texto.
  - Cómo se comprobaría: **por comparación**. Se analiza con el puerto y con la gramática directamente.
  - En Lean: ley `PuertoSintaxis.Cumple.analiza_fiel`, `Puertos.lean`.
- **PUE-23.** Para todo lenguaje sin gramática instalada, sintaxis: analizar contesta "no pude". Nunca una lista de partes, ni vacía.
  - Cómo se comprobaría: **por propiedad**. Se pide analizar en un lenguaje que no existe.
  - En Lean: ley `PuertoSintaxis.Cumple.no_soportado` y teorema `PuertoSintaxis.no_soportado_no_da_arbol`, `Puertos.lean`.
- **PUE-24.** Para todo texto, toda parte que sintaxis: analizar entrega empieza antes de donde termina y termina dentro del texto.
  - Cómo se comprobaría: **por propiedad**. Se generan textos y se revisan las posiciones de cada parte.
  - En Lean: teorema `PuertoSintaxis.partes_dentro`, `Puertos.lean`.
- **PUE-25.** Para el mismo texto, el mismo lenguaje y la misma gramática, sintaxis: analizar entrega las mismas partes, sea cual sea el resto del afuera.
  - Cómo se comprobaría: **por propiedad**. Se analiza dos veces, cambiando lo demás entre una y otra. Sale de PUE-22.
  - En Lean: teorema `PuertoSintaxis.mismo_texto_mismo_arbol`, `Puertos.lean`.

### Para cualquier secuencia de operaciones

- **PUE-26.** Para toda secuencia de reloj: ahora, cada instante es mayor que todos los anteriores.
  - Cómo se comprobaría: **por propiedad**. Se pide la hora muchas veces y se revisa el orden. Un test ve secuencias finitas, no todas.
  - En Lean: leyes `PuertoReloj.Cumple.avanza` y `no_vuelve`; teoremas `PuertoReloj.instantes_crecen` y `no_repite`, `Puertos.lean`.
- **PUE-27.** Para toda secuencia de identidades: nueva en un store, ninguna identidad se entrega dos veces.
  - Cómo se comprobaría: **por propiedad**. Se piden muchas identidades, cerrando y abriendo el store entre medio, y se revisa que no se repitan. Un test ve secuencias finitas, no todas.
  - En Lean: leyes `PuertoIdentidades.Cumple.es_nueva`, `queda_usada` y `no_olvida`; teoremas `PuertoIdentidades.serie_sin_repetir` y `no_repite`, `Puertos.lean`.
- **PUE-28.** Para todo afuera posible del disco, del motor, de git y de las gramáticas, el puerto puede trabajar sobre ese afuera y contestar según él.
  - Cómo se comprobaría: **no se puede con un test**. Habla de todos los afueras posibles. Un test prepara algunos.
  - En Lean: ley `todo_afuera` de `PuertoDisco.Cumple`, `PuertoMotor.Cumple`, `PuertoGit.Cumple` y `PuertoSintaxis.Cumple`, `Puertos.lean`.
- **PUE-29.** Ningún puerto contesta siempre lo mismo: hay afueras en que disco: leer contesta distinto, hay un afuera en que motor: guardar contesta "listo" y lo guardado se lee, y hay un afuera en que git: commit actual entrega un commit.
  - Cómo se comprobaría: **por propiedad**. Se preparan dos afueras distintos y se comprueba que las respuestas cambian. Sale de PUE-28 y de las leyes de cada puerto.
  - En Lean: teoremas `PuertoDisco.leer_no_es_constante`, `PuertoMotor.no_siempre_caido` y `PuertoGit.no_siempre_sin_git`, `Puertos.lean`.
- **PUE-30.** Para el mismo afuera y la misma pregunta, toda lectura contesta lo mismo: el puerto no elige.
  - Cómo se comprobaría: **por propiedad**. Se hace dos veces la misma pregunta sin cambiar el afuera. Sale de PUE-1, PUE-7, PUE-9, PUE-14 a PUE-19 y PUE-22.
  - En Lean: leyes de fidelidad de cada puerto (`lee_lo_que_hay`, `leer_fiel`, `listar_fiel`, `cabeza_fiel`, `enCommit_fiel`, `cambiados_fiel`, `estado_fiel`, `analiza_fiel`), `Puertos.lean`. No hay un teorema que lo diga junto.
- **PUE-37.** Para el reloj y para las identidades, hay al menos un afuera sobre el que el puerto trabaja: el puerto no se cumple sobre un mundo vacío.
  - Cómo se comprobaría: **no se puede con un test**. Habla de que exista un mundo de partida; un test siempre parte de uno. Lo que sí se ve es que un puerto de referencia arranca de un mundo (el reloj desde 0, las identidades desde 0).
  - En Lean: leyes `PuertoReloj.Cumple.hay_mundo` y `PuertoIdentidades.Cumple.hay_mundo`; teoremas `PuertoReloj.mundo_vacio_no_cumple` y `PuertoIdentidades.mundo_vacio_no_cumple`, `Puertos.lean`. Sin esta ley, PUE-26 y PUE-27 se cumplían sobre un mundo vacío sin entregar nunca nada (caso del concilio).

### Lo que el módulo no hace nunca

- **PUE-31.** Ninguna lectura cambia el afuera: después de disco: leer, de las tres lecturas del motor y de sintaxis: analizar, y de cualquiera de las cuatro operaciones de git, el afuera es el mismo que antes.
  - Cómo se comprobaría: **por comparación**. Se compara el afuera antes y después de cada lectura (archivos, base, repositorio).
  - En Lean: por la forma de la operación. Una lectura no devuelve un afuera nuevo, así que no puede cambiarlo. Eso no dice nada de un puerto real.
- **PUE-32.** Ninguna operación recibe ni entrega nodos, relaciones, hechos ni árboles del módulo Árboles.
  - Cómo se comprobaría: **no se puede con un test**. Es una condición sobre la forma de la interfaz. Se revisa leyendo qué recibe y qué entrega cada operación.
  - En Lean: por la forma de la operación. El contrato no usa ninguna definición del grafo ni de Árboles: no puede nombrarlos.
- **PUE-33.** Ninguna respuesta dice si lo que pasó es esperado, reparable o error.
  - Cómo se comprobaría: **no se puede con un test**. Es una condición sobre la forma de las respuestas.
  - En Lean: por la forma de la operación. Las respuestas (`Lectura`, `Escritura`, ahora de `Hallazgos.lean`) no tienen dónde llevar una clase.
- **PUE-34.** Ninguna operación entrega una huella ni un texto normalizado.
  - Cómo se comprobaría: **no se puede con un test**. Es una condición sobre qué operaciones hay. Que disco: leer entrega el contenido tal cual ya lo dice PUE-1.
  - En Lean: por la forma de la operación. Entre las doce operaciones no hay ninguna que resuma o normalice.
- **PUE-35.** Toda lectura del disco, del motor, de git y de sintaxis contesta exactamente una de tres cosas: hay esto, no hay, o no pude con un motivo. Toda escritura (disco y motor) contesta exactamente una de dos: listo, o no pude con un motivo. (La excepción es la lectura de listar, que no tiene "no hay": una base vacía entrega una lista vacía.)
  - Cómo se comprobaría: **por propiedad**. Se revisa la respuesta de cada operación en cada afuera generado y se comprueba que cae en uno de los casos.
  - En Lean: por la forma de la operación. Las respuestas son `Lectura` y `Escritura`, y no tienen otro caso. Eso no dice nada de un puerto real.
- **PUE-36.** Las respuestas de los puertos son las mismas que usa el resto del kernel para leer y escribir: ningún puerto define una lectura o una escritura propia.
  - Cómo se comprobaría: **no se puede con un test**. Es una condición sobre qué definiciones hay en el spec. Se revisa buscando otra lectura de tres casos.
  - En Lean: por la forma de la operación. `Puertos.lean` no define `Lectura` ni `Escritura`: las toma de `Hallazgos.lean`. Ver HAL-40.

## Implementaciones que no cumplen

- La que no mira el disco y contesta siempre lo mismo: PUE-1, PUE-29.
- La que dice "listo" y no escribe: PUE-2, PUE-3.
- La que se niega a escribir cuando afuera se podía: PUE-2, PUE-6.
- La que al fallar deja el archivo a medias: PUE-2, PUE-5.
- La que dice "listo" y no guarda: PUE-8, PUE-10.
- La que al guardar una clave pisa otra: PUE-8, PUE-12.
- La que lista siempre vacío, o lista claves que no existen: PUE-9, PUE-13.
- La que contesta "no hay" o una lista vacía cuando no pudo preguntar a git: PUE-14.
- La que no compara y contesta "nada cambió": PUE-18, PUE-21.
- La que trata un commit que no conoce como un commit vacío: PUE-17.
- La que no analiza y entrega un árbol vacío: PUE-22.
- La que entrega un árbol vacío para un lenguaje que no conoce: PUE-23.
- El reloj detenido, y el que retrocede: PUE-26.
- La que entrega siempre la misma identidad, y la que olvida cuáles entregó: PUE-27.
- La que cumple todo lo demás diciendo que afuera no hay nada, o que nada se puede: PUE-28, PUE-29.
- El reloj o el puerto de identidades sobre un mundo vacío, que "cumplían" sin entregar nunca nada: PUE-37. Está demostrado que no cumplen.
- La que contesta con una respuesta propia, fuera de hay, no hay y no pude: PUE-35, PUE-36.

Cinco cosas que el concilio mostró y no se cerraron: las implementaciones de abajo siguen
cumpliendo el contrato.

- Un puerto de identidades que arranca de cero cada vez que se reabre el store: cumple
  PUE-27 dentro de una apertura, y repite identidades entre aperturas.
- Los motivos vacíos en "no pude": el contrato no pide que el motivo diga algo.
- Las listas con repetidos en git: qué cambió y motor: listar: el contrato las acepta "en
  cualquier orden", y no dice nada de repetir una ruta o una clave.
- Mundos de disco y de git sin relación entre sí: cada puerto tiene su propio afuera (ver
  "Abierto").
- Una gramática con un padre que no existe: PUE-24 mira posiciones, no que el padre de una
  parte sea una parte del mismo análisis.

## Decisiones pendientes

Ninguna de las dos está en `docs/spec/lean/README.md`.

- **Una escritura que falla deja todo igual** (disco y motor). No sale de una frase del spec.
  Mientras tanto el spec eligió que sí: todo o nada. Se puso porque sin eso un error no se
  puede reparar con seguridad. Afecta a PUE-2, PUE-5 y PUE-8.
- **En qué unidad se cuentan las posiciones de una parte**: bytes, caracteres o grafemas.
  Mientras tanto el spec no elige; el modelo cuenta caracteres. Afecta a PUE-24.

## Abierto

- **Hacer correr algo ejecutable.** `docs/spec/abiertos/hooks.md` (sin aprobar) dice que lo
  ejecutable corre por Puertos. Sería un séptimo puerto.
- **Escribir en git.** Hoy es de una librería. Si el kernel lo necesita, falta el puerto.
- **Qué más pide Consulta al motor.** Consulta habla con el motor. Guardar, leer y listar
  puede no alcanzar: transacciones, índices, preguntas que el motor resuelve.
- **Listar y borrar en el disco.** No están. Qué archivos hay se le pregunta a git.
- **Qué le hace un puerto al afuera de otro.** Escribir un archivo cambia lo que git contesta
  sobre su estado. Cada puerto tiene aquí su propio afuera y eso no se dice.
- **La hora de pared.** El reloj entrega instantes en orden. Cómo se relaciona un instante
  con la fecha y la hora no se dice.
- **Identidades entre stores.** La identidad es única dentro de su store. Entre stores no se
  promete nada; va con lo que falta decidir de stores.
- **Si el árbol de partes cubre el texto entero.** Hace falta para escribir la fuente igual
  (principio 2). Es de Árboles, no de este puerto.
- **Cuál parte contiene a cuál.** La tabla dice que cada parte trae cuál la contiene. Ningún
  invariante dice que esa parte exista ni que la contenga de verdad.
- **Leer no cambia nada** (PUE-31) vale en el modelo solo por la forma de las operaciones.
  Falta como ley que se le exija a una implementación.
- **Quién da por cumplido cada puerto.** Anclaje y Proyección dan por cumplido el puerto de
  disco (leer; Proyección también escribir). Grafo queda atado al reloj y a las identidades:
  da por cumplidos PUE-26 y PUE-27 (`ModuloGrafo.ConPuertos`, `Grafo.lean`). Nadie da por
  cumplidos todavía sintaxis: analizar, las cuatro operaciones de git, ni motor: guardar,
  leer y listar. Falta decir quién los usa y qué exige de ellos.
- **La huella no es de este módulo** (PUE-34). Es de Anclaje, un cálculo puro.
- **Qué pasa con el reloj y las identidades cuando no se puede.** Las otras diez operaciones
  pueden contestar "no pude". Estas dos no tienen esa respuesta.
