# Módulo Sostén

Estado: borrador, sin aprobar. Fecha: 2026-11-30. Es el spec del módulo, no del código de hoy.
Su contrato en Lean está en `docs/spec/lean/SldbSpec/Modulos/Sosten.lean`.

## Qué hace

Baja un cambio por las relaciones de apoyo y dice qué quedó firme, movido o suelto. Dice qué
depende de qué.

## Qué no hace

- No arregla nada. No escribe.
- No decide si algo es cierto. Dice si se sostiene.
- No nota los cambios de afuera: eso es de Anclaje.
- No guarda el estado. Lo calcula cada vez.
- No le pone nombre a la relación "se apoya en". El tipo de relación se pasa en cada pregunta.

## De quién depende

- De Grafo: mira el grafo tal como Grafo lo deja ver.
- De Consulta: mira por ella. Cuando Consulta está lista, Sostén responde siempre.
- De Anclaje, para una sola cosa: saber si lo anclado cambió. Eso ya está en el modelo
  (`Grafo.movido` en `docs/spec/lean/SldbSpec/P7_Sosten.lean`) y se usa de ahí.

## Qué entrega

| Operación | Entrada | Salida |
|---|---|---|
| de qué depende | tipo de apoyo, nodo | los nodos a los que llega siguiendo apoyos, y el alcance |
| quiénes dependen | tipo de apoyo, nodo | los nodos que llegan a él: a quién le baja un cambio suyo, y el alcance |
| estado de un nodo | tipo de apoyo, nodo | su estado y si él mismo cayó; o "no se pudo mirar" y por qué |

El estado de una zona no es otra operación: es preguntar el estado de cada nodo de una lista y
contar cuántos hay de cada uno, y cuántos quedaron sin mirar.

### Los estados

Son una propuesta. Salen de `docs/spec/mecanismos/cambio-y-certeza.md`, llevada a apoyos que
se encadenan.

Un nodo **cayó** si su ancla notó un cambio afuera o si se retiró. Un nodo **se sostiene** si
no cayó y, o no se apoya en nada, o se apoya en alguno que se sostiene. Es decir: hay una
cadena de apoyos en pie desde él hasta una base.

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

### Casos

- **Un apoyo caído y otro en pie**: movido. Es el párrafo que se apoyaba en la función y además
  en una prueba, y la prueba sigue igual.
- **Dos apoyos que dependen de lo mismo**: si eso cae, caen los dos y el nodo queda suelto. No
  hizo falta definir "independencia": sale de que sostenerse es llegar a una base.
- **Un ciclo de apoyos**: no se sostiene a sí mismo, porque no llega a ninguna base. No es un
  error por sí solo: si nada cayó, sus nodos están firmes. Si algo cae, los nodos del ciclo que
  no tienen otra cadena hasta una base quedan sueltos.
- **Se retira la única relación de apoyo de un nodo hacia algo caído**: el nodo queda "sin
  apoyos". No pasa a firme. Con solo "en duda o no", ese nodo dejaba de estar en duda porque ya
  no tenía camino hasta lo caído, y parecía arreglado. Con los estados queda dicho lo que es:
  ya no se apoya en nada.

## Qué garantiza

Demostrado sobre el modelo y el contrato:

- Un nodo está en un estado y solo en uno, y se puede calcular siempre.
- El estado es un hecho calculado: borrar lo calculado o rehacerlo no cambia el estado de
  ningún nodo. Si el motor vuelve a decirlo, dice lo mismo.
- Si un nodo cayó, todo lo que el motor entrega como dependiente suyo está en duda.
- Si el motor dice que miró todo, lo que no entregó no depende de ese nodo: un cambio no se lo
  lleva todo.
- Si el motor dice "firme" y que el nodo no cayó, el nodo no está en duda.
- Después de preparar, el motor dice el estado de cualquier nodo, y es el del modelo.
- En un estado listo, la cuenta de una zona es la del modelo y no queda nada sin mirar.
- Preguntar a Sostén no cambia lo que se ve.

## El contrato

Un motor tiene su propio estado. Cumple si:

1. Ninguna de sus tres preguntas cambia lo que su estado se ve.
2. Lo que dice que depende coincide con el modelo: no inventa; si dice "miré todo" no se le
   escapó nada; si no pudo mirar no entrega nada.
3. Si dice un estado, es el del modelo. Y dice que el nodo cayó solo si cayó.
4. Cuando Consulta está lista, mira todo y dice siempre el estado.

Así se prueba un motor: se corre la misma secuencia de operaciones en el modelo y en el motor,
se prepara, y se compara el estado de cada nodo.

Lo que cada ley descarta:

| Ley | Motor tramposo que descarta |
|---|---|
| no cambia lo que se ve | el Sostén que arregla al preguntarle |
| depender, fiel al modelo | el que dice "miré todo y nada depende de nada" |
| el estado es el del modelo | el que dice que todo está firme |
| dice que cayó solo si cayó | el que esconde que el propio nodo cayó |
| responde cuando está listo | el que responde siempre "no se pudo mirar" |

## Abierto

- **Los estados no están aprobados.** Son las decisiones 1, 2 y 24 de
  `docs/spec/lean/README.md`.
- **La duda es del nodo.** `docs/spec/estructuras.md` pone "en qué se apoya" en el hecho.
- **Anclar de nuevo un apoyo**: si limpia a quienes dependían de él (decisión 3). El contrato
  sigue a las definiciones del modelo. Si eso cambia, cambia el modelo y el contrato queda
  igual.
- **Un ciclo sin base**: si debe informarse como hallazgo aunque nada haya caído.
- **Por qué relaciones baja un cambio.** Aquí por un tipo. Falta decir si son varios, y si se
  declaran en el grafo como portadores.
- **Localidad de los cuatro estados.** El modelo la prueba para "en duda", no para los estados.
- **Guardar el estado** como hecho calculado.
- **Medir**: desorden de una zona, pesos por tipo de relación, y cómo se combina la certeza a
  lo largo de un camino.
- **Reformatear**, y si una prueba que corrió sobre la versión anterior cuenta como apoyo. No
  es de Sostén: lo decide la regla de lectura del ancla y quien declara la relación.
