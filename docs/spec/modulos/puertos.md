# Módulo Puertos

Estado: borrador, sin aprobar. Fecha: 2026-11-30. Es el spec del módulo, no del código de hoy.
Su contrato en Lean está en `docs/spec/lean/SldbSpec/Modulos/Puertos.lean`.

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

## De quién depende

De nadie. Tampoco de Errores y hallazgos: tiene su propia respuesta de tres casos.

`docs/spec/mecanismos/modulos.md` dice a la vez que Puertos no depende de nada y que el
vocabulario de errores lo usan todos. Aquí se resuelve así: Puertos no lo usa.

## Qué entrega

Toda lectura contesta una de tres cosas: **hay esto**, **no hay**, o **no pude** (con el
motivo). Toda escritura contesta **listo** o **no pude** (con el motivo).

### Disco

| Operación | Entrada | Salida |
|---|---|---|
| leer | ruta | el contenido, "no hay", o "no pude" |
| escribir | ruta, contenido | "listo" o "no pude" |

### Motor de base de datos

Lo mínimo: pares de clave y valor.

| Operación | Entrada | Salida |
|---|---|---|
| leer | clave | el valor, "no hay", o "no pude" |
| guardar | clave, valor | "listo" o "no pude" |
| listar | | las claves que tienen valor, o "no pude" |

### Git

Solo pregunta.

| Operación | Entrada | Salida |
|---|---|---|
| commit actual | | el commit; "no hay" si el repositorio no tiene commits; "no pude" |
| contenido en un commit | commit, ruta | el contenido; "no hay" si el archivo no está en ese commit; "no pude" si git no conoce el commit |
| qué cambió | dos commits | las rutas que no dicen lo mismo en los dos; "no pude" si no conoce alguno |
| estado de un archivo | ruta | limpio, modificado, sin versionar o ignorado; "no hay" si git no sabe nada de la ruta; "no pude" |

### Sintaxis (tree-sitter)

| Operación | Entrada | Salida |
|---|---|---|
| analizar | lenguaje, texto | las partes del texto, cada una con su tipo, dónde empieza, dónde termina y cuál la contiene; "no pude" si no hay gramática para ese lenguaje |

### Reloj

| Operación | Entrada | Salida |
|---|---|---|
| ahora | | un instante |

### Identidades

| Operación | Entrada | Salida |
|---|---|---|
| nueva | | una identidad que nunca se entregó en ese store |

## Qué garantiza

Todo esto está demostrado a partir del contrato, y vale para cualquier implementación que lo
cumpla.

Disco:

- Lo que se escribió se lee.
- Escribir una ruta no cambia lo que se lee en otra.
- Una escritura que falla no cambia nada.
- Escribir solo contesta "no pude" cuando afuera no se puede. El puerto no falla porque quiere.

Motor:

- Lo guardado se lee. Vale lo último que se guardó bajo una clave.
- Guardar una clave no cambia otra.
- Listar y leer no se contradicen: una clave sale al listar si y solo si leerla da algo.

Git:

- Si no se le puede preguntar a git, todo contesta "no pude". Nunca una lista vacía.
- Entre un commit y él mismo no cambió nada.
- Si un archivo no está en la lista de lo que cambió, dice lo mismo en los dos commits. "Nada
  cambió" solo se contesta habiendo comparado.

Sintaxis:

- El mismo texto con el mismo lenguaje da las mismas partes.
- Toda parte cae dentro del texto.
- Un lenguaje sin gramática es "no pude". Nunca un árbol vacío.

Reloj:

- Cada instante es mayor que todos los anteriores. Es lo que Grafo necesita para que todo
  hecho sea anterior al reloj.

Identidades:

- Nunca se entrega dos veces la misma identidad en un store.

Leer no cambia nada de lo de afuera. En el contrato eso está por la forma de las operaciones:
una lectura no devuelve un afuera nuevo. En una implementación se comprueba comparando el
afuera antes y después.

## El contrato

Es de refinamiento, como el de Grafo, pero contra un modelo del afuera. El modelo dice qué hay
afuera: qué contenido tiene cada ruta, qué pares guarda el motor, qué commits conoce el
repositorio, qué gramáticas están instaladas.

Una implementación dice cómo se lee el afuera real como ese modelo. Cumple si lo que contesta
es lo que el modelo dice que hay, y si al escribir el afuera cambia como cambia el modelo.

Además, todo afuera posible tiene que poder verse. Sin eso, un puerto cumpliría diciendo que
afuera nunca hay nada.

Así se prueba una implementación: el test prepara un afuera (archivos, un repositorio, una
base), hace las mismas preguntas al puerto y al modelo, y compara.

Qué implementación tramposa descarta cada ley:

| Ley | Qué descarta |
|---|---|
| disco: leer contesta lo que hay | el que no mira el disco y contesta siempre lo mismo |
| disco: escribir hace lo que el modelo | el que dice "listo" y no escribe; el que se niega a escribir cuando afuera se podía; el que al fallar deja el archivo a medias |
| motor: leer y guardar fieles | el que dice "listo" y no guarda; el que al guardar una clave pisa otra |
| motor: listar fiel | el que lista siempre vacío; el que lista claves que no existen |
| git: sin git, "no pude" | el que contesta "no hay" o una lista vacía cuando no pudo preguntar |
| git: qué cambió es fiel | el que no compara y contesta "nada cambió" |
| git: commit desconocido es "no pude" | el que trata un commit que no conoce como un commit vacío |
| sintaxis: con gramática, lo que la gramática lee | el que no analiza y entrega un árbol vacío |
| sintaxis: sin gramática, "no pude" | el que entrega un árbol vacío para un lenguaje que no conoce |
| reloj: avanza y no vuelve | el reloj detenido; el que retrocede |
| identidades: es nueva, queda usada, no olvida | el que entrega siempre la misma; el que olvida cuáles entregó |
| todo afuera posible se puede ver | el que cumple todo lo demás diciendo que afuera no hay nada, o que nada se puede |

## Abierto

Decisiones pendientes, marcadas en el Lean:

- **Una escritura que falla deja todo igual** (disco y motor). No sale de una frase del spec.
  Se puso porque sin eso un error no se puede reparar con seguridad.
- **En qué unidad se cuentan las posiciones de una parte**: bytes, caracteres o grafemas.

Lo que el spec no dice y aquí no se fijó:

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
- **Leer no cambia nada**, como ley que se pueda comprobar en una implementación y no solo
  por la forma de las operaciones.
