# Módulo Anclaje

Estado: borrador, sin aprobar. Fecha: 2026-11-30. Es el spec del módulo, no del código de hoy.
Una forma de comprobarlo está en `docs/spec/lean/SldbSpec/Modulos/Anclaje.lean` (el contrato) y
`docs/spec/lean/SldbSpec/Modulos/AnclajeModelo.lean` (el ancla y las operaciones).

## Qué hace

Ata un nodo a una parte de una fuente, recuerda qué vio y nota que cambió. Aplica lo que
decide: sus operaciones que escriben reciben el estado y lo devuelven cambiado, con un reporte.

Lo que recuerda es un ancla: dónde estaba la parte, su contenido exacto, su huella, y con qué
regla se leyó.

Es el dueño del ancla. Grafo no la conoce: para Grafo es una carga que guarda sin leer.
Anclaje dice cómo se escribe un ancla como carga y cómo se lee de vuelta, cuál es la vigente
de un nodo, y cuándo un nodo "cambió afuera".

## Qué no hace

- No decide qué significa un cambio ni a quién afecta. Eso es de Sostén.
- No escribe en el grafo por otro camino que las operaciones de Grafo. Sus tres operaciones
  que escriben (anclar, notar un cambio, anclar de nuevo) son secuencias de crear un nodo y
  anotar, y las aplica ella misma. Qué queda en el grafo se dice contra el modelo, salvo la
  identidad, el instante y el orden.
- No escribe en una fuente. Comprobar mira y las otras tres escriben solo en el grafo.
- No clasifica lo que informa. Un aviso es un hallazgo sin clase: clasifica quien expone la
  operación.
- No busca la parte en otro lado. Si la dirección ya no la nombra, lo dice y nada más. La
  reconexión es consecuencia de un anclaje nuevo (JP, 2026-11-27).
- No crea relaciones. Anclar una parte que contiene otras da un nodo, el de la parte marcada.
  Una parte de adentro es nodo solo si alguien la marca también. Si una está dentro de otra lo
  contesta Árboles; quien quiera esa relación en el grafo la declara.
- No parte fuentes ni abre archivos. Lo único que sabe del afuera es lo que el puerto de disco
  contesta al leer.
- No lee un "dónde" por su cuenta: leerlo y escribirlo es de Árboles.
- No declara las reglas de lectura. Son contenido declarado, como una regla o una consulta
  guardada: alguien las declara y Anclaje las recibe. Dónde se declaran sigue abierto.

## Entradas y salidas

| Operación | Recibe | Entrega | Qué cambia |
|---|---|---|---|
| anclar | el disco, el estado, autor, dónde, regla | el estado y un reporte. Se hizo si hay parte, se conoce la regla y el autor no es un cálculo; si no, no se hizo, con su aviso | el grafo: un nodo nuevo y lo que se vio, con el contenido exacto y la huella. Si no se hizo, nada |
| comprobar | el disco, un ancla | una vista: igual; cambió (con la huella de ahora); desapareció; o no se pudo mirar, siempre con su aviso | nada |
| notar un cambio | el disco, el estado, autor, nodo | el estado y un reporte. Comprueba el ancla vigente del nodo. Si cambió o desapareció, se hizo; si es igual, no hacía falta; si no se pudo mirar o el nodo no tiene ancla, no se hizo, con su aviso | el grafo: un hecho observado que dice el cambio. En los otros casos, nada |
| anclar de nuevo | el disco, el estado, autor, nodo, dónde, regla, motivo | el estado y un reporte. Se hizo si hay parte, se conoce la regla, el nodo existe y el autor no es un cálculo; si no, no se hizo, con su aviso | el grafo: un ancla más para ese nodo y el motivo declarado. Si no se hizo, nada |

Las tres operaciones que escriben están definidas como secuencias de operaciones de Grafo, y
lo que dejan se dice con `ModuloGrafo.Deja` (el estado de después se ve como lo que deja esa
secuencia, con alguna identidad libre y algún instante libre):

| Operación de Anclaje | Operaciones de Grafo | Condición |
|---|---|---|
| anclar | crear un nodo; anotar sobre él, como observación, la carga de lo visto | el autor no es un cálculo |
| notar un cambio | anotar sobre el nodo, como observación, la carga del cambio | el nodo tiene un ancla vigente |
| anclar de nuevo | anotar sobre el nodo, como observación, la carga de lo visto; anotar, como declaración, la carga del motivo | el nodo existe y el autor no es un cálculo |

Si no se cumple la condición, lo que se ve del grafo queda igual y el reporte dice "no se hizo".
Un cálculo no ancla ni ancla de nuevo: es "no se hizo".

### El ancla, la vigente y "cambió afuera"

Un **ancla** se guarda como un hecho observado sobre su nodo, con una carga de clase
"ancla.visto" que lleva el dónde, el contenido, la regla y la huella. La fecha del ancla es la
del hecho.

El **ancla vigente** de un nodo es la más nueva de las suyas, por instante y no por el lugar
en una lista.

Un nodo **cambió afuera** si tiene un ancla y hay un cambio observado sobre él posterior a
todas sus anclas. Antes esto se llamaba "movido" en el modelo del grafo. "Movido" queda solo
para el estado de Sostén.

### El afuera

Qué hay en cada fuente en este momento. Anclaje recibe el mundo del disco (`w`) y lo único que
sabe del afuera es lo que `PuertoDisco.leer` contesta sobre él: una lectura de tres casos, la
del vocabulario base (`Lectura`): hay un texto, no hay, o no se pudo, con su motivo. Anclaje no
define sus propias respuestas ni recibe una función suelta para leer. En los invariantes,
"afuera" quiere decir eso: lo que el puerto de disco contesta al leer.

### Cómo se busca una parte

Por la dirección que guardó el ancla, y por nada más. Se abre la fuente de ahora, se lee como
árbol y se resuelve la dirección. El resultado es una lectura (`Lectura`), una de tres:

- **hay**, con el contenido exacto de la parte: la dirección nombra una sola;
- **no hay**: la fuente no está, o la dirección no nombra nada;
- **no pude**, con su motivo: no se pudo abrir la fuente, no se entiende el "dónde", o la
  dirección nombra más de una parte. No se elige.

### La huella y la regla de lectura

La **regla de lectura** dice qué se observa de un contenido. Ahí se decide qué cuenta como
cambio. Si reformatear una función es un cambio lo decide la regla con que se ancló.

La **huella** es el resumen de lo que la regla observa en el contenido. Dos reglas distintas
pueden dar dos huellas.

La función de resumen con que se hace la huella es de Anclaje (`ModuloAnclaje.resumen`). Es un
cálculo puro, no un puerto: Puertos no la entrega (PUE-34).

Comprobar compara lo que la regla observa, no las huellas. La huella es un atajo en un solo
sentido: huellas distintas, observado distinto. Dos huellas iguales no prueban que nada
cambió.

### Cómo se escribe y se lee un "dónde"

Un "dónde" es una fuente y una dirección dentro de ella. Quien emite las direcciones es quien
las lee: Árboles. Leer un "dónde" es `ModuloArboles.lugar` y escribirlo es
`ModuloArboles.donde`. Árboles promete que se leen de vuelta (`donde_ida_y_vuelta`). Por eso
toda parte que Árboles entrega se puede anclar: el "dónde" hecho con su dirección la halla
(ANC-40 y ANC-39).

### Lo que comprobar entrega

Una vista (`Vista`): lo que vio, o "no se pudo mirar" con al menos un aviso que dice por qué.
Lo que vio es uno de tres valores: igual, cambió (con la huella de ahora) o desapareció. "No se
pudo mirar" no es un valor propio de Anclaje: es el único del kernel, y no se puede armar sin
su aviso.

### Lo comprobado y lo que queda dicho

Notar un cambio comprueba el ancla vigente del nodo y deja dicho lo que vio. "Cambió" y
"desapareció" dejan un hecho observado sobre el nodo del ancla y el reporte dice "se hizo".
"Igual" no deja nada y el reporte dice "no hacía falta". "No se pudo mirar" no deja nada y el
reporte dice "no se hizo", con el aviso: quien no pudo mirar no dice que algo cambió ni que no
cambió. Un nodo sin ancla no siente nada: "no se hizo".

### Los reportes

Anclar, notar un cambio y anclar de nuevo terminan con un reporte (`Reporte`): se hizo, no
hacía falta, o no se hizo, con sus avisos. Un reporte está bien hecho (`Reporte.Bien`) si todo
aviso dice qué pasó y un "no se hizo" trae al menos un aviso que dice por qué. Anclaje no
clasifica los avisos.

Notar un cambio sigue a comprobar: queda dicho siempre que la regla observa otra cosa, aunque
la huella nueva coincida con la del ancla. Antes notar decidía por la huella, y un cambio con
la misma huella se veía al comprobar y no quedaba en el grafo.

Editar (Proyección) compara otra cosa: el contenido exacto. Un cambio solo de formato puede
ser "igual" para comprobar y choque para editar.

## Qué necesita de otros

| De quién | Qué necesita | Qué da por cumplido |
|---|---|---|
| Árboles | leer un texto como árbol, resolver la dirección, el contenido exacto de la parte, leer un "dónde" (`lugar`) y escribirlo (`donde`) | la ley `donde_ida_y_vuelta` (un "dónde" escrito se lee de vuelta) y que una dirección de una parte la resuelve, para ANC-39 y ANC-40. Los demás invariantes de aquí valen sobre cualquier Árboles |
| Errores y hallazgos | el vocabulario base: la lectura de tres casos (`Lectura`), el aviso (`Aviso`), el reporte (`Reporte`, `Reporte.Bien`) y la vista (`Vista`) | nada: Anclaje usa el vocabulario y no define el suyo |
| Grafo | crear un nodo, anotar y ver; y decir qué deja una secuencia de operaciones (`ModuloGrafo.Deja`, salvo la identidad, el instante y el orden) | GRA-11 y GRA-31 (qué dejan crear un nodo y anotar), para ANC-20, ANC-21 y ANC-22. GRA-26 (no se quita un hecho observado), para ANC-24 |
| Puertos | abrir una fuente: el puerto de disco (disco: leer) | el contrato de `PuertoDisco`: PUE-1 (disco: leer contesta lo que el archivo tiene), PUE-3 (leer después de escribir entrega lo escrito), PUE-4 (escribir no toca otra fuente) y PUE-5 (una escritura fallida no cambia nada). Anclaje no escribe, así que usa sobre todo PUE-1 |
| Quien declara las reglas de lectura | qué reglas hay, por nombre (`Entorno.reglas`) | nada. Son contenido declarado. Dónde se declaran está abierto |
| Quien llama | el autor, y el mundo del disco de ahora | no está dicho qué módulo llama |

## Invariantes

En `En Lean:` los nombres son de `Anclaje.lean` (el contrato, `ModuloAnclaje.Cumple Dk G arb e`:
puerto de disco, Grafo, Árboles y las reglas de lectura) y de `AnclajeModelo.lean` (el ancla y
las operaciones). Los dos están en
`docs/spec/lean/SldbSpec/Modulos/`.

### De cada operación

Anclar:

- **ANC-1.** Para todo afuera en que el "dónde" da una parte, toda regla conocida y todo autor que no es un cálculo, anclar deja en el grafo un nodo nuevo anclado a ese dónde, con el contenido exacto de la parte, la huella de lo que la regla observa en él y esa regla, y reporta "se hizo". (Texto anterior: "anclar entrega la operación anclar con …". Cambió: Anclaje aplica lo que decide.)
  - Cómo se comprobaría: **por propiedad**. Se arma un afuera con una parte conocida, se ancla y se revisan el contenido y la huella del ancla que queda en el grafo.
  - En Lean: ley `ModuloAnclaje.Cumple.ancla_lo_visto`, `Anclaje.lean`.
- **ANC-2.** Para todo afuera en que el "dónde" no da una parte, para toda regla que no se conoce y para todo autor que es un cálculo, anclar deja lo que se ve del grafo igual y reporta "no se hizo". (Texto anterior: "anclar no entrega nada", sin el caso del cálculo. Cambió: ahora aplica, y un cálculo no ancla.)
  - Cómo se comprobaría: **por propiedad**. Se ancla sobre una fuente que no está, una dirección que no nombra nada, una ambigua, una regla inventada y un autor que es un cálculo.
  - En Lean: ley `ModuloAnclaje.Cumple.no_ancla_a_ciegas`, `Anclaje.lean`.

Comprobar:

- **ANC-3.** Para todo afuera y toda ancla, comprobar contesta "igual" si y solo si la parte está, la regla se conoce y la regla observa en la parte lo mismo que en el contenido que el ancla guardó.
  - Cómo se comprobaría: **por propiedad**. Se ancla, se cambia el afuera de las formas que cuentan (otro contenido, solo formato, borrar la parte, borrar la fuente, fuente ilegible) y se revisa lo que comprobar contesta.
  - En Lean: ley `ModuloAnclaje.Cumple.igual_exacto`, `Anclaje.lean`.
- **ANC-4.** Para todo afuera y toda ancla, comprobar contesta "cambió" si y solo si la parte está, la regla se conoce y la regla observa otra cosa. La huella que trae es la de lo de ahora.
  - Cómo se comprobaría: **por propiedad**. Igual que ANC-3.
  - En Lean: ley `ModuloAnclaje.Cumple.cambio_exacto`, `Anclaje.lean`.
- **ANC-5.** Para todo afuera y toda ancla, comprobar contesta "desapareció" si y solo si la fuente no está o la dirección no nombra nada.
  - Cómo se comprobaría: **por propiedad**. Igual que ANC-3.
  - En Lean: ley `ModuloAnclaje.Cumple.desaparecio_exacto`, `Anclaje.lean`.
- **ANC-6.** Para todo afuera y toda ancla, comprobar contesta "no se pudo mirar" si y solo si no se pudo buscar la parte (no se pudo abrir la fuente, no se entiende el "dónde" o la dirección nombra varias), o la parte está y no se conoce la regla. Siempre con su aviso (ver ANC-36).
  - Cómo se comprobaría: **por propiedad**. Igual que ANC-3. Sale de ANC-3, ANC-4 y ANC-5.
  - En Lean: teorema `ModuloAnclaje.noSePudo_exacto`, `Anclaje.lean`.
- **ANC-7.** Para todo afuera en que el "dónde" da una parte y toda regla conocida, comprobar contra ese mismo afuera un ancla que guarda el contenido de esa parte contesta "igual".
  - Cómo se comprobaría: **por propiedad**. Se ancla y se comprueba sin tocar nada. Sale de ANC-3.
  - En Lean: teorema `ModuloAnclaje.recien_anclado_igual`, `Anclaje.lean`.
- **ANC-8.** Para toda ancla que guarda la huella de lo que vio, si la huella de lo de ahora es distinta, comprobar contesta "cambió".
  - Cómo se comprobaría: **por propiedad**. Sale de ANC-4.
  - En Lean: teorema `ModuloAnclaje.huella_distinta_es_cambio`, `Anclaje.lean`.
- **ANC-9.** Para la misma parte cambiada solo de formato, comprobar contesta "igual" con una regla que no mira el formato y "cambió" con una que lo mira.
  - Cómo se comprobaría: **por propiedad**. Se ancla la misma parte con dos reglas, se reformatea y se comprueban las dos. Sale de ANC-3 y ANC-4.
  - En Lean: teorema `ModuloAnclaje.reformatear_lo_decide_la_regla`, `Anclaje.lean`.
- **ANC-10.** Para toda ancla cuya parte ya no está en su dirección, comprobar contesta "desapareció", aunque haya en otra dirección una parte con la misma huella.
  - Cómo se comprobaría: **por propiedad**. Se mueve la parte a otro lugar de la fuente y se comprueba. Sale de ANC-5.
  - En Lean: ley `ModuloAnclaje.Cumple.desaparecio_exacto`, `Anclaje.lean`. La búsqueda mira solo la dirección del ancla (`hallar`).

Anclar de nuevo:

- **ANC-11.** Para todo afuera en que el "dónde" da una parte, toda regla conocida, todo nodo que existe y todo autor que no es un cálculo, anclar de nuevo deja en el grafo, para ese nodo, un ancla con el contenido exacto de la parte de ahora, su huella y esa regla, y el motivo declarado, y reporta "se hizo". (Texto anterior: "anclar de nuevo entrega la operación anclar de nuevo con …". Cambió: Anclaje aplica lo que decide.)
  - Cómo se comprobaría: **por propiedad**. Igual que ANC-1, con el motivo.
  - En Lean: ley `ModuloAnclaje.Cumple.reancla_lo_visto`, `Anclaje.lean`.
- **ANC-12.** Para todo afuera en que el "dónde" no da una parte, para toda regla que no se conoce, para todo nodo que no existe y para todo autor que es un cálculo, anclar de nuevo deja lo que se ve del grafo igual y reporta "no se hizo". (Texto anterior: "anclar de nuevo no entrega nada", sin los casos del nodo y del cálculo. Cambió: ahora aplica.)
  - Cómo se comprobaría: **por propiedad**. Igual que ANC-2, y con un nodo que no existe.
  - En Lean: ley `ModuloAnclaje.Cumple.no_reancla_a_ciegas`, `Anclaje.lean`.

La huella:

- **ANC-13.** Para el mismo contenido y la misma regla, la huella que anclar y anclar de nuevo guardan es la misma.
  - Cómo se comprobaría: **por propiedad**. Se ancla dos veces la misma parte con la misma regla y se comparan las huellas.
  - En Lean: por la forma de la operación. En ANC-1 y ANC-11 la huella es el resumen de lo que la regla observa en el contenido, y nada más entra. Eso no dice nada de un motor real.

Lo que queda en el grafo:

- **ANC-14.** Después de anclar, con un autor que no es un cálculo, una regla conocida y una parte que está, hay un nodo más y ninguna relación más, el ancla de ese nodo guarda el contenido y la huella de lo que había afuera, y comprobarla contra el mismo afuera contesta "igual". (Texto anterior: "Después de aplicar lo que anclar entrega". Cambió: anclar aplica.)
  - Cómo se comprobaría: **por propiedad**. Se ancla una parte que contiene otras y se mira el grafo. Depende de ANC-20.
  - En Lean: teorema `ModuloAnclaje.anclar_en_el_grafo`, `Anclaje.lean`, sobre el estado del motor.
- **ANC-15.** Para todo nodo anclado, si comprobar su ancla vigente contesta "desapareció" o "cambió", después de notar un cambio hay un hecho observado sobre ese nodo que dice el cambio, el nodo queda como cambiado afuera y el reporte dice "se hizo". (Texto anterior: "después de aplicar lo que sale de un 'desapareció' o de un 'cambió' cuya huella no es la del ancla vigente". La condición sobre la huella salió: notar un cambio sigue a comprobar. Y notar ahora aplica.)
  - Cómo se comprobaría: **por propiedad**. Se cambia el afuera, se nota un cambio y se busca el hecho. Se repite con un resumen constante, para que la huella no cambie.
  - En Lean: teorema `ModuloAnclaje.comprobado_queda_dicho`, `Anclaje.lean`.
- **ANC-16.** Para todo nodo anclado, si comprobar su ancla vigente contesta "igual", notar un cambio deja lo que se ve del grafo igual y reporta "no hacía falta"; si contesta "no se pudo mirar", lo deja igual y reporta "no se hizo". (Texto anterior: "Para toda comprobación que contesta 'igual' o 'no se pudo mirar', no sale ninguna operación". Cambió: no hay operación que entregar; notar aplica y reporta. El "no se pudo mirar" ya no es una respuesta propia de Anclaje.)
  - Cómo se comprobaría: **por propiedad**. Se nota un cambio con el afuera sin cambios y con una fuente ilegible, y se compara lo que se ve antes y después.
  - En Lean: leyes `ModuloAnclaje.Cumple.nota_igual` y `ModuloAnclaje.Cumple.nota_sin_mirar`, `Anclaje.lean`.

Las operaciones sobre el grafo (eran invariantes de Grafo):

- **ANC-18.** Para todo nodo sin ancla, notar un cambio deja el grafo exactamente igual y reporta "no se hizo". (Era GRA-7. Texto anterior: sin el reporte.)
  - Cómo se comprobaría: **por propiedad**. Se nota un cambio sobre un nodo creado sin anclar y se compara lo que se ve.
  - En Lean: teorema `sin_ancla_no_siente`, `AnclajeModelo.lean`, para el modelo; ley `ModuloAnclaje.Cumple.nota_sin_ancla`, `Anclaje.lean`, para el reporte.
- **ANC-19.** Para todo nodo anclado, si la regla observa en la parte lo mismo que en lo que el ancla guardó, comprobar contesta "igual", notar un cambio reporta "no hacía falta" y lo que se ve del grafo queda exactamente igual. Y si la regla observa otra cosa, notar un cambio lo deja dicho, coincida o no la huella. (Era GRA-8, con este texto: "Para todo nodo anclado, notar un cambio con la misma huella que su ancla vigente deja el grafo exactamente igual". Cambió: ya no decide la huella, decide lo que la regla observa. Lo confirma JP.)
  - Cómo se comprobaría: **por propiedad**. Se ancla, se cambia el afuera de modo que la regla observe lo mismo, y de modo que observe otra cosa con un resumen constante; se comprueba y se mira qué sale.
  - En Lean: teoremas `ModuloAnclaje.igual_no_es_cambio` y `ModuloAnclaje.misma_huella_puede_ser_cambio`, `Anclaje.lean`.
- **ANC-20.** Después de anclar con un autor que no es un cálculo, hay un nodo más y ninguna relación más, y el ancla vigente de ese nodo guarda el dónde, el contenido, la huella y la regla que se pasaron. (Era GRA-12.)
  - Cómo se comprobaría: **por propiedad**. Se ancla y se mira. Depende de GRA-11 y GRA-31.
  - En Lean: teorema `anclar_un_nodo`, `AnclajeModelo.lean`.
- **ANC-21.** Después de anclar de nuevo, los nodos son los mismos, el nodo tiene un ancla más, que pasa a ser la vigente, y queda declarado quién lo hizo y por qué. (Era GRA-13.)
  - Cómo se comprobaría: **por propiedad**. Depende de GRA-31.
  - En Lean: teorema `reanclar_mismo_nodo`, `AnclajeModelo.lean`.
- **ANC-22.** Después de notar un cambio, los nodos, las relaciones y las anclas son los mismos; a lo más hay un hecho observado más. (Era GRA-14.)
  - Cómo se comprobaría: **por propiedad**. Depende de GRA-31.
  - En Lean: teorema `notarCambio_solo_observa`, `AnclajeModelo.lean`.
- **ANC-23.** Un ancla solo aparece con anclar o con anclar de nuevo: ninguna operación de Grafo que el sistema expone toca las anclas, y notar un cambio tampoco. (Era la segunda mitad de GRA-24.)
  - Cómo se comprobaría: **por propiedad**. Después de cada operación de otra clase se comparan las anclas.
  - En Lean: teoremas `paso_no_toca_anclas` y `anclas_solo_por_anclaje`, `AnclajeModelo.lean`.
- **ANC-24.** Ninguna operación quita un ancla. (Era GRA-28.)
  - Cómo se comprobaría: **por propiedad**. Después de cada operación, toda ancla de antes sigue. Depende de GRA-26.
  - En Lean: teoremas `paso_anclas` y `pasoAncla_anclas`, `AnclajeModelo.lean`.
- **ANC-25.** Para toda secuencia, desde un store nuevo, de operaciones de Anclaje y de operaciones de Grafo que no anotan una observación a mano, todo hecho observado habla de un nodo que tiene un ancla.
  - Cómo se comprobaría: **por propiedad**. Se generan secuencias con esas operaciones y se revisa cada hecho observado. Un test ve secuencias finitas, no todas.
  - En Lean: teorema `desde_vacio_observadoConAncla`, `AnclajeModelo.lean`. Que Grafo solo no lo garantiza: `cruda_rompe_el_sensor`.
- **ANC-26.** Anclar dos veces lo mismo (mismo dónde, mismo contenido, misma huella, misma regla) da dos nodos distintos y ninguna relación entre ellos.
  - Cómo se comprobaría: **por propiedad**. Se ancla dos veces y se cuentan nodos y relaciones.
  - En Lean: teorema `anclar_igual_no_une`, `AnclajeModelo.lean`.
- **ANC-27.** Se puede anclar sobre un store nuevo, sin haber declarado ninguna clase ni tipo de relación, y lo que se ve queda bien formado.
  - Cómo se comprobaría: **por propiedad**. Se crea un store, se ancla y se mira.
  - En Lean: teorema `anclar_sin_tipos`, `AnclajeModelo.lean`.
- **ANC-28.** Lo que Anclaje escribe como carga se lee de vuelta como la misma ancla; y todo hecho que se lee como ancla es un hecho observado sobre su nodo, con su fecha y con esa carga.
  - Cómo se comprobaría: **por propiedad**. Se generan anclas, se escriben como carga, se leen y se comparan.
  - En Lean: teoremas `Hecho.ancla?_visto` y `Hecho.ancla?_some`, `AnclajeModelo.lean`.
- **ANC-29.** Después de notar un cambio sobre un nodo anclado, el nodo cambió afuera. Después de anclarlo de nuevo, ya no. Limpiar lo calculado no cambia qué nodos cambiaron afuera.
  - Cómo se comprobaría: **por propiedad**. Se ancla, se nota un cambio, se limpia lo calculado, se ancla de nuevo, y se pregunta cada vez.
  - En Lean: teoremas `notarCambio_deja_cambiado`, `reanclar_no_cambiado` y `limpiar_mismo_cambiado`, `AnclajeModelo.lean`.
- **ANC-30.** Para todo autor que es un cálculo, anclar y anclar de nuevo dejan lo que se ve del grafo exactamente igual y reportan "no se hizo". (Texto anterior: sin el reporte.)
  - Cómo se comprobaría: **por propiedad**.
  - En Lean: leyes `ModuloAnclaje.Cumple.no_ancla_a_ciegas` y `ModuloAnclaje.Cumple.no_reancla_a_ciegas`, `Anclaje.lean`. En el modelo, teorema `calculo_no_ancla`, `AnclajeModelo.lean`, para anclar. Para anclar de nuevo, la condición está en `Grafo.reanclar`, sin teorema.

Notar un cambio y los reportes:

- **ANC-31.** Para todo nodo con ancla vigente cuya comprobación contesta "cambió" con la huella `h`, notar un cambio deja en el grafo un hecho observado sobre ese nodo que dice el cambio con la huella `h`, y reporta "se hizo".
  - Cómo se comprobaría: **por propiedad**. Se ancla, se cambia el afuera de modo que la regla observe otra cosa, se nota un cambio y se busca el hecho.
  - En Lean: ley `ModuloAnclaje.Cumple.nota_cambio`, `Anclaje.lean`.
- **ANC-32.** Para todo nodo con ancla vigente cuya comprobación contesta "desapareció", notar un cambio deja en el grafo un hecho observado sobre ese nodo que dice el cambio, sin huella, y reporta "se hizo".
  - Cómo se comprobaría: **por propiedad**. Se ancla, se borra la parte, se nota un cambio y se busca el hecho.
  - En Lean: ley `ModuloAnclaje.Cumple.nota_desaparicion`, `Anclaje.lean`.
- **ANC-33.** Para todo nodo con ancla vigente cuya comprobación contesta "igual", notar un cambio deja lo que se ve del grafo igual y reporta "no hacía falta".
  - Cómo se comprobaría: **por propiedad**. Se ancla, no se toca el afuera, se nota un cambio y se compara lo que se ve.
  - En Lean: ley `ModuloAnclaje.Cumple.nota_igual`, `Anclaje.lean`, y teorema `ModuloAnclaje.igual_no_es_cambio`.
- **ANC-34.** Para todo nodo con ancla vigente cuya comprobación contesta "no se pudo mirar", notar un cambio deja lo que se ve del grafo igual y reporta "no se hizo". Quien no pudo mirar no dice que algo cambió ni que no cambió.
  - Cómo se comprobaría: **por propiedad**. Se ancla, se deja la fuente ilegible, se nota un cambio y se compara lo que se ve.
  - En Lean: ley `ModuloAnclaje.Cumple.nota_sin_mirar`, `Anclaje.lean`.
- **ANC-35.** Anclar, notar un cambio y anclar de nuevo entregan siempre un reporte bien hecho: todo aviso dice qué pasó, y todo "no se hizo" trae al menos un aviso que dice por qué.
  - Cómo se comprobaría: **por propiedad**. Se corren las tres operaciones con entradas que se hacen y que no se hacen, y se revisa cada reporte.
  - En Lean: leyes `ModuloAnclaje.Cumple.anclar_reporta`, `ModuloAnclaje.Cumple.notar_reporta` y `ModuloAnclaje.Cumple.reanclar_reporta`, `Anclaje.lean`, y teorema `ModuloAnclaje.no_se_hizo_trae_aviso`.
- **ANC-36.** Cuando comprobar no pudo mirar, la vista trae al menos un aviso que dice por qué.
  - Cómo se comprobaría: **por propiedad**. Se comprueba con una fuente ilegible, una dirección ambigua y una regla desconocida, y se revisa que haya aviso.
  - En Lean: por la forma de la operación. Una vista "no se miró" no se puede armar sin su aviso. Eso no dice nada de un motor real. `ModuloAnclaje.noSePudo_exacto` dice cuándo ocurre.
- **ANC-37.** Después de anclar de nuevo con un autor que no es un cálculo, los nodos son los mismos, el ancla vigente del nodo es la nueva, con lo que se pasó, y el nodo ya no está como cambiado afuera.
  - Cómo se comprobaría: **por propiedad**. Se ancla, se nota un cambio, se ancla de nuevo y se mira el grafo. Sale de ANC-11, ANC-21 y ANC-29.
  - En Lean: teorema `ModuloAnclaje.deja_reanclado`, `Anclaje.lean`.
- **ANC-38.** Lo que Anclaje dice del grafo (qué anclas hay, cuál es la vigente, qué nodos cambiaron afuera) no depende del orden de los hechos ni de los contadores de identidad e instante.
  - Cómo se comprobaría: **por propiedad**. Se aplican las mismas operaciones en dos motores que numeran distinto y se comparan anclas, ancla vigente y nodos cambiados afuera.
  - En Lean: teoremas `Grafo.Equiv.anclas`, `anclas_igual` y `cambiado_de`, `AnclajeModelo.lean`.

Las direcciones de Árboles y anclar:

- **ANC-39.** Para toda parte que Árboles entrega de una fuente que el puerto de disco puede leer, toda regla conocida y todo autor que no es un cálculo, anclar con el "dónde" hecho con la dirección de esa parte reporta "se hizo".
  - Cómo se comprobaría: **por propiedad**. Se generan fuentes, se piden a Árboles sus partes, se ancla con el "dónde" de cada una y se revisa el reporte. Sale de ANC-1 y ANC-40.
  - En Lean: teorema `ModuloAnclaje.ancla_lo_que_arboles_entrega`, `Anclaje.lean`.
- **ANC-40.** Para toda parte de una fuente que se puede leer, buscar el "dónde" hecho con la dirección de esa parte halla esa parte, con su contenido exacto.
  - Cómo se comprobaría: **por propiedad**. Se generan fuentes y partes y se busca el "dónde" de cada una. Depende de la ley de Árboles `donde_ida_y_vuelta` y de que la dirección de una parte la resuelve.
  - En Lean: teorema `hallar_direccion`, `Anclaje.lean`. Usa la ley `donde_ida_y_vuelta`, `Arboles.lean`.

### Lo que el módulo no hace nunca

- **ANC-17.** Comprobar no cambia nada. Ninguna operación de Anclaje escribe en una fuente. (Texto anterior: "Anclar, comprobar y anclar de nuevo no cambian nada por sí solas: ni el grafo, ni una fuente. Entregan una respuesta o una operación". Ya no vale: anclar, notar un cambio y anclar de nuevo cambian el grafo, porque Anclaje aplica lo que decide.)
  - Cómo se comprobaría: **por comparación**. Se compara el grafo y las fuentes antes y después de comprobar, y las fuentes antes y después de cada una de las otras tres.
  - En Lean: por la forma de la operación. Comprobar recibe el afuera y un ancla y entrega una vista: no recibe el estado ni devuelve nada que cambie. Ninguna de las cuatro devuelve un afuera. Eso no dice nada de un motor real.

"No busca la parte en otro lado" es ANC-10. "No crea relaciones" es ANC-14 y ANC-20.

## Implementaciones que no cumplen

- La que ancla sin leer; la que guarda el lugar y no lo visto; la que inventa la huella:
  ANC-1. Está demostrado que anclar sin leer no cumple.
- La que nunca ancla (deja el grafo igual aunque la parte esté): ANC-1, ANC-39. Está demostrado
  (`nuncaAncla_no_cumple`). Antes cumplía: lo halló el concilio, con un entorno que no
  reconocía ninguna dirección. Ahora no cumple con ningún Árboles que cumpla, porque toda parte
  que Árboles entrega se puede anclar.
- La que crea un nodo atado a nada: ANC-2.
- La que nunca nota nada: ANC-3, ANC-5. Está demostrado que contestar siempre "igual" no
  cumple. También la que nunca deja dicho un cambio: ANC-15, ANC-31 y ANC-32. Está demostrado.
- La que compara solo huellas (con un resumen constante contesta siempre "igual"): ANC-3,
  ANC-4. Está demostrado (`soloHuella_no_cumple`). El ejemplo del concilio usa `entornoLiteral`
  y `discoB` (una fuente que ahora dice "b").
- La que dice "se hizo" sin hacer, o "no se hizo" sin aviso: ANC-35.
- La que deja dicho un cambio cuando no se pudo mirar: ANC-34.
- La que avisa cambios que no hay; la que trae una huella que no es la de ahora: ANC-4.
- La que confunde "no está" con "no pude mirar": ANC-5, ANC-6.
- La que al anclar de nuevo guarda lo viejo, o pierde el motivo: ANC-11.
- La que ancla de nuevo a ciegas: ANC-12.
- La que deja anclar o anclar de nuevo a un cálculo: ANC-2, ANC-12, ANC-30.

## Decisiones pendientes

Los números son los de `docs/spec/lean/README.md`.

- **14. La huella, ¿es función del contenido y de la regla, o la trae el sensor?** Fijado así
  en esta etapa, lo confirma JP: es función del contenido y de la regla, es de Anclaje
  (`ModuloAnclaje.resumen`, ya no es un parámetro sin dueño) y es solo un atajo. Notar un cambio ya no decide por ella. Afecta a ANC-1, ANC-8, ANC-11, ANC-13,
  ANC-15 y ANC-19.
- **15. Si lo de afuera vuelve a lo que se vio, ¿se anula el cambio?** Fijado así, lo confirma
  JP: no. Comprobar contesta "igual" y no sale ninguna operación. El cambio notado antes sigue
  dicho, y solo anclar de nuevo lo quita (ANC-29). Afecta a ANC-3 y ANC-16.
- **26. El nombre "cambió afuera".** Reemplaza a "movido" para lo que nota un ancla. "Movido"
  queda para el estado de Sostén. Los nombres de los estados no están aprobados.
- **4. ¿Un cálculo puede observar?** Aquí el autor lo pone quien pide notar un cambio, y puede
  ser un cálculo. Un cálculo no ancla ni ancla de nuevo (ANC-30), pero sí nota. Afecta a ANC-15
  y ANC-31.

## Abierto

- **Candidatos.** Si la dirección ya no nombra la parte, se podría ofrecer partes de otra
  dirección con la misma huella. Si se agrega, entran como hechos propuestos y nunca
  reconectan. No está en los invariantes. Así lo hace
  `kimun/src/kimun/kernel/anchoring/marks.cljc`.
- **Releer y reapuntar.** En kimun son dos cosas: releer es una observación nueva de la misma
  unidad, reapuntar se declara. Aquí es una sola operación, anclar de nuevo, como en el modelo.
- **Dónde se declaran las reglas de lectura.** Son contenido declarado, como una regla o una
  consulta guardada, y alguien las declara. Si es en el grafo, en el store o en un paquete no
  está dicho. Aquí llegan como dato (`Entorno.reglas`).
- **Cuánto aguanta una dirección.** Si alguien inserta algo antes y la dirección es por
  posición, el sensor dirá "cambió". Es de cada lenguaje.
- **Un ancla a algo que no es un archivo**, como el resultado de ejecutar algo:
  `docs/spec/abiertos/hooks.md`.
- **Juntar** varios anclajes que dicen lo mismo no es de este módulo.
- **Anclar dice por qué no se hizo, pero no lo clasifica.** El reporte trae un aviso con el
  porqué (ANC-35). Si el porqué es esperado o es un error lo decide quien expone la operación.
- **"No se entiende el dónde"** como causa de "no se pudo mirar" está en el modelo. El texto
  anterior de esta página no lo decía.
- `docs/architecture/anchoring.md` y `docs/architecture/code-anchoring.md` describen el
  anclaje de hoy. Este spec no los sigue.
