# Módulo Consulta

Estado: borrador, sin aprobar. Fecha: 2026-11-30. Es el spec del módulo, no del código de hoy.
Su contrato en Lean está en `docs/spec/lean/SldbSpec/Modulos/Consulta.lean`.

## Qué hace

Responde preguntas sobre el grafo, en un solo lenguaje. Toda respuesta dice hasta dónde miró.
Evalúa una condición, que es una pregunta más.

## Qué no hace

- No escribe. Preguntar no cambia el grafo, y tampoco arregla lo que encuentra.
- No conoce modelos ni documentos.
- No fija cuál es el lenguaje. Este spec dice qué tiene que cumplir cualquiera.
- No dispara nada: ninguna acción corre porque alguien preguntó.

## De quién depende

De Grafo: mira el grafo tal como Grafo lo deja ver.

## Qué entrega

| Operación | Entrada | Salida |
|---|---|---|
| preguntar | una consulta | lo hallado y el alcance: miró todo, miró una parte (y qué faltó), o no pudo mirar (y por qué) |
| evaluar una condición | una consulta | se cumple, no se cumple, o no se pudo mirar (y por qué) |
| preparar | | el motor rehace lo que calcula para responder (un índice). Lo que se ve no cambia |

Una condición es una consulta. Se cumple si halla al menos uno. No se cumple solo si miró todo
y no halló nada. En cualquier otro caso no se pudo mirar.

"Preparar" no está entre lo que `docs/spec/mecanismos/modulos.md` nombra para Consulta. Se
suma porque sin él no se puede exigir que el motor mire alguna vez.

Preguntar por un eje no es otra operación. Un eje es una consulta declarada: un nodo lleva la
consulta, se lee del grafo y se pregunta como cualquier otra. El cruce de dos ejes es la
consulta que junta lo que piden los dos.

### Qué trae un lenguaje

- Qué pide cada consulta. Sin eso no se puede decir que una respuesta es honesta.
- La respuesta de referencia de cada consulta, que mira solo el grafo.
- Cómo se lee una consulta desde el texto con que quedó guardada.

### Cómo se guarda una consulta en el grafo

Un nodo lleva una consulta como un hecho declarado de texto. La consulta del nodo es la del
texto declarado más nuevo que el lenguaje sabe leer. Un nodo retirado no lleva ninguna.

## Qué garantiza

Demostrado sobre el contrato; lo hereda cualquier motor que lo cumpla:

- Después de cualquier número de preguntas, el estado se ve igual.
- Ninguna respuesta inventa: lo que entrega cumple lo que la consulta pide.
- Una respuesta vacía que dice "miré todo" significa que no hay nada.
- Si el motor dice "miré todo" antes y después de otras preguntas, entrega lo mismo: preguntar
  no cambia la respuesta.
- Después de preparar, el motor responde lo mismo que el modelo.
- Si dice que una condición se cumple, hay algo que la cumple. Si dice que no, no hay nada.
- La consulta que un nodo lleva sale solo de un texto que alguien declaró sobre ese nodo. Lo
  calculado no la cambia: borrar y rehacer lo calculado deja las mismas consultas.
- El cruce de dos ejes declarados es honesto respecto de lo que piden los dos.

## El contrato

Un motor tiene su propio estado. El lenguaje dice qué responde el modelo a cada consulta,
mirando solo el grafo. El motor cumple si:

1. Preguntar, evaluar y preparar no cambian lo que su estado se ve.
2. Nunca dice más que el modelo. No entrega algo que el modelo no entrega. Si dice "miré
   todo", el modelo también y no se le escapó nada. Si dice "no pude mirar", no entrega nada.
3. Puede decir menos que el modelo por una causa suya, como un índice sin construir. Pero hay
   un estado "listo" en que responde lo mismo que el modelo, y preparar deja listo cualquier
   estado.
4. El veredicto de una condición sigue las mismas tres reglas.

Dos respuestas son iguales si tienen los mismos elementos. El orden no es parte del contrato.

Así se prueba un motor: se corre la misma secuencia de operaciones en el modelo y en el motor,
se prepara, se hace la misma pregunta en los dos lados y se compara.

Lo que cada ley descarta:

| Ley | Motor tramposo que descarta |
|---|---|
| no cambia lo que se ve | el que escribe o arregla al preguntar |
| no inventa | el que entrega cosas que el modelo no halla |
| si dice todo, es todo | el que responde siempre "miré todo y no hay nada" |
| si no pudo mirar, no entrega | el que entrega algo y además dice que no miró |
| listo y preparar | el que responde siempre "no pude mirar" |
| veredicto | el que dice siempre "se cumple", siempre "no se cumple" o siempre "no se pudo mirar" |

## Abierto

- **Cómo se guarda una consulta.** Tres caminos. El que está aquí: un texto declarado sobre el
  nodo, que el lenguaje lee. Otro: un dicho propio del núcleo para "este nodo lleva esta
  consulta". El tercero: la consulta entera como nodos y relaciones. El tercero es lo que de
  verdad pide el principio 4, porque con un texto la consulta está en la red pero la red no
  puede recorrerla ni relacionarla por dentro.
- **Qué es evaluar una condición.** La lectura de arriba (cumplir es hallar al menos uno) es
  de quien tradujo. `docs/spec/mecanismos/modulos.md` solo nombra la operación.
- **El orden y las repeticiones de una respuesta.** No son parte del contrato.
- **Quién puede cambiar la consulta de un nodo.** Hoy, cualquiera que pueda declarar un texto
  sobre él.
- **Cuándo el propio lenguaje dice "miré una parte".** El alcance del modelo es parte de la
  definición del lenguaje. Solo se le exige ser honesto.
- **Cuál es el lenguaje.** Hay una propuesta de que sea Datalog
  (`docs/spec/mecanismos/modelo-semantico-comparacion.md`); este contrato no depende de eso.
- **Una consulta que cruza stores.**
