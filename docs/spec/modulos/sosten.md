# Módulo Sostén

Estado: borrador, sin aprobar. Fecha: 2026-11-30. Es el spec del módulo, no del código de hoy.
Una forma de comprobarlo está en `docs/spec/lean/SldbSpec/Modulos/Sosten.lean`.

## Qué hace

Baja un cambio por las relaciones de apoyo y dice qué quedó firme, movido o suelto. Dice qué
depende de qué.

## Qué no hace

- No arregla nada. No escribe.
- No decide si algo es cierto. Dice si se sostiene.
- No nota los cambios de afuera: eso es de Anclaje.
- No guarda el estado. Lo calcula cada vez.
- No le pone nombre a la relación "se apoya en". El tipo de relación se pasa en cada pregunta.

## Entradas y salidas

| Operación | Recibe | Entrega | Qué cambia |
|---|---|---|---|
| de qué depende | tipo de apoyo, nodo | los nodos a los que llega siguiendo apoyos, y el alcance: miró todo, miró una parte, o no pudo mirar | nada de lo que se ve del grafo |
| quiénes dependen | tipo de apoyo, nodo | los nodos que llegan a él (a quién le baja un cambio suyo), y el alcance: miró todo, miró una parte, o no pudo mirar | nada de lo que se ve del grafo |
| estado de un nodo | tipo de apoyo, nodo | su estado (sin apoyos, firme, movido o suelto) y si él mismo cayó; o "no se pudo mirar" y por qué | nada de lo que se ve del grafo |

El estado de una zona no es otra operación: es preguntar el estado de cada nodo de una lista y
contar cuántos hay de cada uno, y cuántos quedaron sin mirar.

### Apoyo, depender y caer

Un nodo **se apoya** en otro si hay entre ellos una relación del tipo de apoyo que no está
retirada. Un nodo **depende** de otro si llega a él siguiendo apoyos, en uno o más pasos.

Un nodo **cayó** si su ancla notó un cambio afuera o si se retiró.

Un nodo **se sostiene** si no cayó y, o no se apoya en nada, o se apoya en alguno que se
sostiene. Es decir: hay una cadena de apoyos en pie desde él hasta una base.

Un nodo está **en duda** si cayó, o si cayó algo de lo que depende.

### Los estados

Son una propuesta. Salen de `docs/spec/mecanismos/cambio-y-certeza.md`, llevada a apoyos que
se encadenan.

| Estado | Cuándo |
|---|---|
| sin apoyos | no se apoya en nada. No tiene certeza que medir |
| firme | se apoya en algo, y nada de lo que depende cayó |
| movido | algo de lo que depende cayó, y le queda un apoyo que se sostiene |
| suelto | algo de lo que depende cayó, y ningún apoyo suyo se sostiene |

El estado mira los apoyos del nodo, no al nodo. Si el propio nodo cayó, se dice aparte.

Dos nombres que chocan. En el modelo, `Grafo.movido` dice que el ancla de un nodo notó un
cambio. Aquí "movido" es el estado de un nodo al que se le cayó un apoyo y le queda otro. Son
cosas distintas.

## Qué necesita de otros

| De quién | Qué necesita | Qué da por cumplido |
|---|---|---|
| Grafo | ver: mira el grafo tal como Grafo lo deja ver. Para SOS-11, también limpiar y rehacer lo calculado | GRA-2, para SOS-11. Los demás invariantes de aquí hablan de lo que se ve y valen sobre cualquier Grafo |
| Consulta | mira por ella: cuándo el estado está listo, y preparar | CON-10 (preparar deja listo), para SOS-5. Para SOS-4 solo usa qué es "listo" |
| Anclaje | una sola cosa: saber si lo anclado cambió | nada de su contrato. Lo lee del grafo: un hecho observado de cambio posterior al ancla vigente. Que ese hecho exista cuando afuera cambió es ANC-15, y además alguien tiene que aplicar lo que Anclaje entrega. No está dicho quién |

## Invariantes

En `En Lean:` los nombres son de `Sosten.lean`. El contrato es `ModuloSosten.Cumple`.

### De cada operación

- **SOS-1.** Para todo estado, tipo de apoyo y nodo, de qué depende es fiel al modelo: todo lo que entrega es algo de lo que el nodo depende; si dice "miré todo", entrega todo aquello de lo que depende; y si dice "no pude mirar", no entrega nada.
  - Cómo se comprobaría: **por comparación**. Se corre la misma secuencia de operaciones en el modelo y en el motor y se compara la lista.
  - En Lean: ley `ModuloSosten.Cumple.dependeDe_fiel`, `Sosten.lean`.
- **SOS-2.** Para todo estado, tipo de apoyo y nodo, quiénes dependen es fiel al modelo: todo lo que entrega depende del nodo; si dice "miré todo", lo que no entregó no depende de él; y si dice "no pude mirar", no entrega nada.
  - Cómo se comprobaría: **por comparación**. Igual que SOS-1.
  - En Lean: ley `ModuloSosten.Cumple.dependientes_fiel` y teorema `ModuloSosten.fuera_no_se_entera`, `Sosten.lean`.
- **SOS-3.** Para todo estado, tipo de apoyo y nodo, si estado de un nodo dice un estado, es el del modelo; y dice que el nodo cayó si y solo si cayó.
  - Cómo se comprobaría: **por comparación**. Se compara el estado de cada nodo con el que calcula el modelo.
  - En Lean: ley `ModuloSosten.Cumple.estado_cierto` y teorema `ModuloSosten.estado_es_el_del_modelo`, `Sosten.lean`.
- **SOS-4.** Para todo estado en que Consulta está lista, de qué depende y quiénes dependen dicen "miré todo", y estado de un nodo dice siempre un estado.
  - Cómo se comprobaría: **por propiedad**. Se prepara y se revisa que ninguna respuesta diga "una parte" ni "no se pudo mirar".
  - En Lean: leyes `ModuloSosten.Cumple.listo_dependeDe`, `listo_dependientes` y `listo_estado`, `Sosten.lean`.
- **SOS-5.** Después de preparar, estado de un nodo dice, para cualquier nodo, el estado del modelo sobre lo que se veía antes de preparar.
  - Cómo se comprobaría: **por comparación**. Se corre la misma secuencia de operaciones en el modelo y en el motor, se prepara, y se compara el estado de cada nodo. Sale de SOS-3 y SOS-4, y depende de CON-10.
  - En Lean: teorema `ModuloSosten.preparar_y_estado`, `Sosten.lean`.
- **SOS-6.** Para todo nodo que cayó, todo lo que quiénes dependen entrega está en duda.
  - Cómo se comprobaría: **por propiedad**. Se hace caer un nodo y se revisa cada dependiente. Sale de SOS-2.
  - En Lean: teoremas `ModuloSosten.cambio_baja` y `enDuda_iff`, `Sosten.lean`.
- **SOS-7.** Para todo nodo del que estado de un nodo dice "firme" y que no cayó, el nodo no está en duda.
  - Cómo se comprobaría: **por propiedad**. Sale de SOS-3.
  - En Lean: teoremas `ModuloSosten.firme_no_miente` y `firme_sin_duda`, `Sosten.lean`.
- **SOS-8.** Para todo estado en que Consulta está lista y toda lista de nodos, la cuenta de la zona es la del modelo y no queda ningún nodo sin mirar.
  - Cómo se comprobaría: **por comparación**. Se cuenta en el modelo y en el motor. Sale de SOS-3 y SOS-4.
  - En Lean: teorema `ModuloSosten.zona_lista`, `Sosten.lean`.

Los estados:

- **SOS-9.** Para todo grafo, tipo de apoyo y nodo, el nodo está en un estado y solo en uno, y ese estado se puede calcular siempre.
  - Cómo se comprobaría: **por propiedad**. Se generan grafos, con ciclos, y se calcula el estado de cada nodo.
  - En Lean: teoremas `estado_unico`, `estado_correcto` y `estado_es_el_calculado`, `Sosten.lean`.
- **SOS-10.** Para todo nodo con un apoyo que cayó y otro apoyo que se sostiene, el estado es movido.
  - Cómo se comprobaría: **por propiedad**. Se arma el caso: un párrafo apoyado en una función y en una prueba, cae la función.
  - En Lean: teoremas `otro_apoyo_sostiene` y `Ejemplo.movido_con_prueba`, `Sosten.lean`.
- **SOS-11.** Después de limpiar lo calculado, y después de rehacerlo, el estado de cada nodo es el mismo que antes; si el motor lo vuelve a decir, dice lo mismo.
  - Cómo se comprobaría: **por propiedad**. Se pregunta el estado, se limpia o se rehace, y se pregunta de nuevo. Depende de GRA-2 y GRA-18.
  - En Lean: teoremas `estado_no_mira_calculados` y `ModuloSosten.estado_se_rehace_igual`, `Sosten.lean`.
- **SOS-12.** Para todo nodo cuyos apoyos se apoyan todos en un mismo nodo y solo en él, si ese nodo cae, el estado es suelto, tenga dos apoyos o veinte.
  - Cómo se comprobaría: **por propiedad**. Se arma el caso: la prueba se apoya en la misma función.
  - En Lean: teoremas `caen_juntos` y `Ejemplo.suelto_si_la_prueba_depende`, `Sosten.lean`.
- **SOS-13.** Para todo nodo desde el que no se llega a ninguna base, el nodo no se sostiene. Un ciclo de apoyos en que nada cayó tiene sus nodos firmes.
  - Cómo se comprobaría: **por propiedad**. Se arma un ciclo, se mira el estado, se hace caer un nodo y se mira de nuevo.
  - En Lean: teoremas `sin_base_no_se_sostiene` y `Ejemplo.ciclo_firme_y_sin_base`, `Sosten.lean`.
- **SOS-14.** Después de retirar la única relación de apoyo de un nodo, su estado es "sin apoyos". No pasa a firme.
  - Cómo se comprobaría: **por propiedad**. Se arma un nodo con un solo apoyo caído, se retira la relación y se mira el estado.
  - En Lean: teorema `retirar_ultimo_apoyo`, `Sosten.lean`.

### Lo que el módulo no hace nunca

- **SOS-15.** Ninguna de las tres preguntas cambia lo que se ve del grafo.
  - Cómo se comprobaría: **por comparación**. Se compara lo que se ve antes y después de cada pregunta.
  - En Lean: leyes `ModuloSosten.Cumple.dependeDe_no_cambia`, `dependientes_no_cambia` y `estado_no_cambia`, `Sosten.lean`.
- **SOS-16.** Ninguna pregunta mira afuera: con el mismo grafo responde lo mismo, sea cual sea el contenido de las fuentes.
  - Cómo se comprobaría: **por propiedad**. Se cambia una fuente sin comprobar su ancla y se pregunta de nuevo: el estado no cambia.
  - En Lean: por la forma de la operación. Las tres preguntas reciben el estado del motor y nada del afuera. Eso no dice nada de un motor real.

"No arregla nada" y "no escribe" son SOS-15. "No nota los cambios de afuera" es SOS-16.

## Implementaciones que no cumplen

- La que arregla al preguntarle: SOS-15. Está demostrado.
- La que dice "miré todo y nada depende de nada": SOS-2. Está demostrado.
- La que dice que todo está firme: SOS-3. Está demostrado.
- La que esconde que el propio nodo cayó: SOS-3.
- La que responde siempre "no se pudo mirar": SOS-4, con CON-10. Está demostrado.

## Decisiones pendientes

Los números son los de `docs/spec/lean/README.md`.

- **1. ¿La duda es del nodo o del hecho?** El spec eligió: del nodo. `docs/spec/estructuras.md`
  pone "en qué se apoya" en el hecho. Afecta a todos los invariantes de este módulo.
- **2. ¿Qué estado tiene algo con un apoyo caído y otro firme?** El spec eligió los cuatro
  estados: movido si le queda un apoyo que se sostiene. No hizo falta definir "independencia":
  sale de que sostenerse es llegar a una base. Afecta a SOS-3, SOS-9, SOS-10, SOS-12 y SOS-13.
- **24. Retirar el último apoyo saca de la duda.** El spec eligió: el nodo queda "sin apoyos",
  no firme. Afecta a SOS-14.
- **3. ¿Anclar de nuevo un apoyo limpia a quienes dependían de él?** En el modelo, sí. Los
  invariantes siguen las definiciones del modelo: si eso cambia, cambia el modelo y los
  invariantes quedan igual. Afecta a qué es "cayó", y por eso a SOS-3 y SOS-6.

## Abierto

- **Un ciclo sin base**: si debe informarse como hallazgo aunque nada haya caído.
- **Por qué relaciones baja un cambio.** Aquí por un tipo. Falta decir si son varios, y si se
  declaran en el grafo como portadores.
- **Localidad de los cuatro estados.** El modelo la prueba para "en duda", no para los estados.
- **Guardar el estado** como hecho calculado. "No guarda el estado" no tiene invariante: no se
  puede ver desde afuera si el motor lo guarda.
- **Medir**: desorden de una zona, pesos por tipo de relación, y cómo se combina la certeza a
  lo largo de un camino.
- **Reformatear**, y si una prueba que corrió sobre la versión anterior cuenta como apoyo. No
  es de Sostén: lo decide la regla de lectura del ancla y quien declara la relación.
- **Qué pasa fuera de un estado listo.** El motor puede decir "una parte" o "no se pudo
  mirar". No está dicho que tenga que decir por qué con un hallazgo.
