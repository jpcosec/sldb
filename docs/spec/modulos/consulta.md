# Módulo Consulta

Estado: borrador, sin aprobar. Fecha: 2026-11-30. Es el spec del módulo, no del código de hoy.
Una forma de comprobarlo está en `docs/spec/lean/SldbSpec/Modulos/Consulta.lean`.

## Qué hace

Responde preguntas sobre el grafo, en un solo lenguaje. Toda respuesta dice hasta dónde miró,
y trae un aviso por cada cosa que no miró. Evalúa una condición, que es una pregunta más.

## Qué no hace

- No escribe. Preguntar no cambia el grafo, y tampoco arregla lo que encuentra.
- No conoce modelos ni documentos.
- No fija cuál es el lenguaje. Este spec dice qué tiene que cumplir cualquiera.
- No dispara nada: ninguna acción corre porque alguien preguntó.

## Entradas y salidas

| Operación | Recibe | Entrega | Qué cambia |
|---|---|---|---|
| preguntar | una consulta | lo hallado y el alcance: miró todo, miró una parte (y qué faltó), o no pudo mirar (y por qué); y un aviso, sin clase, por cada cosa que faltó. Es una **mirada**: la respuesta con sus avisos | nada de lo que se ve del grafo. El motor puede guardar algo suyo (una caché) |
| evaluar una condición | una consulta | se cumple, no se cumple, o no se pudo mirar, con al menos un aviso que dice por qué | nada de lo que se ve del grafo. El motor puede guardar algo suyo |
| preparar | nada | nada. El motor queda listo | lo que el motor calcula para responder (un índice). Lo que se ve del grafo no cambia |

"Preparar" no está entre lo que `docs/spec/mecanismos/modulos.md` nombra para Consulta. Se
suma porque sin él no se puede exigir que el motor mire alguna vez.

Los avisos no tienen clase: Consulta no clasifica. Clasificarlos es de quien expone la
operación (Errores y hallazgos).

### El modelo y el estado listo

El lenguaje dice qué responde el **modelo** a cada consulta, mirando solo el grafo. El motor
tiene su propio estado. Puede decir menos que el modelo por una causa suya, como un índice
sin construir. Un estado está **listo** cuando el motor tiene todo lo que necesita para
responder.

Dos respuestas son iguales si tienen los mismos elementos. El orden no cuenta.

### Una condición

Una condición es una consulta. Se cumple si halla al menos uno. No se cumple solo si miró todo
y no halló nada. En cualquier otro caso no se pudo mirar, y la condición trae un aviso por cada cosa que
faltó. "No se pudo mirar" es el mismo de todo el kernel (una **vista**): no existe sin al
menos un aviso que diga por qué.

### Qué trae un lenguaje

- Qué pide cada consulta. Sin eso no se puede decir que una respuesta es honesta.
- La respuesta de referencia de cada consulta, que mira solo el grafo.
- Cómo se lee una consulta desde el texto con que quedó guardada.

Una respuesta es **honesta** respecto de lo que se pide si no entrega nada que no lo cumpla,
si cuando dice "miré todo" entrega todo lo que lo cumple, y si cuando dice "no pude mirar" no
entrega nada. Esa definición, y la de alcance y respuesta, no son de Consulta: son del
vocabulario base (Errores y hallazgos) y Consulta las usa. Una consulta es honesta si su
respuesta lo es sobre cualquier grafo.

### Cómo se guarda una consulta en el grafo

Un nodo lleva una consulta como un hecho declarado de texto. La consulta del nodo es la del
texto declarado más nuevo que el lenguaje sabe leer. Un nodo retirado no lleva ninguna.

### Un eje

Preguntar por un eje no es otra operación. Un eje es una consulta declarada: un nodo lleva la
consulta, se lee del grafo y se pregunta como cualquier otra. El cruce de dos ejes es la
consulta que junta lo que piden los dos.

## Qué necesita de otros

| De quién | Qué necesita | Qué da por cumplido |
|---|---|---|
| Grafo | ver: mira el grafo tal como Grafo lo deja ver. Para CON-12, también limpiar y rehacer lo calculado | GRA-18, para CON-12. Ningún invariante de aquí pone GRA-2 como condición: todos hablan de "lo que se ve". Pero sin GRA-2 lo que se ve puede no ser lo que se hizo. `docs/spec/lean/README.md` dice que Consulta da por cumplido a Grafo |
| Errores y hallazgos | el vocabulario base: alcance, respuesta, honesta, aviso, mirada y vista | `Mirada.Bien`: lo que faltó tiene su aviso (CON-18). No necesita ninguna clase ni política |
| El lenguaje de consultas | qué pide cada consulta, su respuesta de referencia y cómo se lee desde un texto. Llega como parámetro | que la respuesta de referencia de cada consulta sea honesta respecto de lo que pide (`Lenguaje.Bien`). No está dicho de qué módulo es el lenguaje |
| Puertos | `docs/spec/mecanismos/modulos.md` dice que Consulta habla con el motor de base de datos | no está dicho. Ningún invariante de aquí usa uno de Puertos |

## Invariantes

En `En Lean:` los nombres son de `Consulta.lean`, salvo los del vocabulario base (`Mirada`,
`Vista`, `Respuesta.Honesta`), que son de `Hallazgos.lean`. El contrato es
`ModuloConsulta.Cumple`. Los archivos están en `docs/spec/lean/SldbSpec/Modulos/`.
`Accion.lean` es el contrato del módulo Acción.

### De cada operación

Preguntar:

- **CON-1.** Para todo estado y toda consulta, todo lo que preguntar entrega lo entrega también el modelo sobre lo que ese estado se ve.
  - Cómo se comprobaría: **por comparación**. Se hace la misma pregunta al modelo y al motor.
  - En Lean: ley `ModuloConsulta.Cumple.no_inventa`, `Consulta.lean`.
- **CON-2.** Para todo estado y toda consulta, si preguntar dice "miré todo", el modelo también lo dice y preguntar entrega todo lo que el modelo entrega.
  - Cómo se comprobaría: **por comparación**.
  - En Lean: ley `ModuloConsulta.Cumple.todo_es_todo`, `Consulta.lean`.
- **CON-3.** Para todo estado y toda consulta, si preguntar dice "no pude mirar", no entrega nada.
  - Cómo se comprobaría: **por propiedad**. Se revisa toda respuesta que diga "no pude mirar".
  - En Lean: ley `ModuloConsulta.Cumple.nada_es_nada`, `Consulta.lean`.
- **CON-4.** Para todo estado listo y toda consulta, preguntar entrega los mismos elementos y el mismo alcance que el modelo.
  - Cómo se comprobaría: **por comparación**.
  - En Lean: ley `ModuloConsulta.Cumple.listo_exacto`, `Consulta.lean`.
- **CON-5.** Para toda consulta, todo lo que preguntar entrega cumple lo que la consulta pide; y si dice "miré todo", entrega todo lo que lo cumple.
  - Cómo se comprobaría: **por propiedad**. Se comprueba sobre el grafo, uno por uno, lo que la consulta pide. Sale de CON-1, CON-2 y de que el lenguaje es honesto.
  - En Lean: teorema `ModuloConsulta.respuesta_honesta`, `Consulta.lean`.
- **CON-6.** Para toda consulta, si preguntar entrega una respuesta vacía y dice "miré todo", no hay nada en el grafo que cumpla lo que la consulta pide.
  - Cómo se comprobaría: **por propiedad**. Sale de CON-5.
  - En Lean: teorema `ModuloConsulta.vacio_y_todo_es_no_hay`, `Consulta.lean`.
- **CON-18.** Para todo estado y toda consulta, preguntar entrega un aviso por cada cosa que dice que quedó sin mirar, y si algún aviso dejó algo sin mirar, no dice "miré todo".
  - Cómo se comprobaría: **por propiedad**. Se generan consultas que el motor mira entera y a medias, y se compara el alcance con los avisos.
  - En Lean: ley `ModuloConsulta.Cumple.mira_bien`, `Consulta.lean`; la regla es `Mirada.Bien`, `Hallazgos.lean`.

Evaluar una condición:

- **CON-7.** Para todo estado y toda consulta, si evaluar dice "se cumple", el modelo halla algo; y si dice "no se cumple", el modelo miró todo y no halló nada.
  - Cómo se comprobaría: **por comparación**.
  - En Lean: leyes `ModuloConsulta.Cumple.cumple_es_cumple` y `no_cumple_es_no`, `Consulta.lean`.
- **CON-8.** Para todo estado listo y toda consulta, el veredicto de evaluar es el que da la respuesta del modelo: se cumple si halla al menos uno, no se cumple si miró todo y no halló nada, y no se pudo mirar en otro caso.
  - Cómo se comprobaría: **por comparación**.
  - En Lean: ley `ModuloConsulta.Cumple.listo_veredicto`; teoremas `Evaluacion.de_seCumple` y `Evaluacion.de_noSeCumple`, `Consulta.lean`.
- **CON-9.** Para toda consulta, si evaluar dice "se cumple", hay algo en el grafo que cumple lo que la consulta pide; y si dice "no se cumple", no hay nada.
  - Cómo se comprobaría: **por propiedad**. Sale de CON-7 y de que el lenguaje es honesto.
  - En Lean: teorema `ModuloConsulta.veredicto_honesto`, `Consulta.lean`.
- **CON-19.** Para todo estado y toda consulta, si evaluar dice "no se pudo mirar", trae al menos un aviso que dice por qué; y en un estado listo trae un aviso por cada cosa que el modelo dice que faltó.
  - Cómo se comprobaría: **por propiedad**. Se evalúan consultas que no se pueden mirar y se cuentan los avisos. En un estado listo, también por comparación con el modelo.
  - En Lean: teorema `Vista.sin_aviso_es_visto`, `Hallazgos.lean`, para el primer aviso; ley `ModuloConsulta.Cumple.listo_veredicto` con la definición `Evaluacion.de`, `Consulta.lean`, para uno por cada cosa que faltó. No hay un teorema solo para esto último.

Preparar:

- **CON-10.** Después de preparar, el estado está listo: preguntar entrega los mismos elementos y el mismo alcance que el modelo sobre lo que se veía antes de preparar.
  - Cómo se comprobaría: **por comparación**. Se corre la misma secuencia de operaciones en el modelo y en el motor, se prepara, se hace la misma pregunta en los dos lados y se compara.
  - En Lean: ley `ModuloConsulta.Cumple.preparar_listo` y teorema `ModuloConsulta.preparar_y_preguntar`, `Consulta.lean`.

La consulta que un nodo lleva:

- **CON-11.** Para todo nodo que lleva una consulta, el nodo no está retirado y hay un hecho declarado sobre ese nodo con un texto en que el lenguaje lee esa consulta.
  - Cómo se comprobaría: **por propiedad**. Se arma un grafo, se pregunta por la consulta de cada nodo y se busca el hecho.
  - En Lean: teorema `Lenguaje.guardada_de_texto`, `Consulta.lean`.
- **CON-12.** Después de limpiar lo calculado, y después de rehacerlo, cada nodo lleva la misma consulta que antes.
  - Cómo se comprobaría: **por propiedad**. Se compara la consulta de cada nodo antes y después.
  - En Lean: teoremas `Lenguaje.guardada_sin_calculados` y `Lenguaje.guardada_recalcular`, `Consulta.lean`.
- **CON-13.** Para todo estado listo y todo nodo, preguntar por la consulta que el nodo lleva entrega lo mismo que el modelo; y si el nodo no lleva ninguna, entrega "no pude mirar" y dice que el nodo no lleva una consulta.
  - Cómo se comprobaría: **por comparación**.
  - En Lean: teoremas `ModuloConsulta.porNodo_listo` y `Lenguaje.declarada_honesta`, `Consulta.lean`.
- **CON-14.** Para dos nodos que llevan una consulta, el cruce de sus dos ejes es honesto respecto de lo que piden los dos.
  - Cómo se comprobaría: **por propiedad**. Se comprueba sobre el grafo que cada cosa entregada cumple las dos consultas.
  - En Lean: teorema `Lenguaje.cruce_de_declarados`, `Consulta.lean`.

### Para cualquier secuencia de operaciones

- **CON-15.** Después de cualquier secuencia de preguntar, evaluar y preparar, lo que se ve del grafo es igual que antes: no hay un hecho más ni uno menos.
  - Cómo se comprobaría: **por comparación**. Se compara lo que se ve antes y después de muchas preguntas. Que valga para todas las secuencias no se puede con un test.
  - En Lean: leyes `ModuloConsulta.Cumple.preguntar_no_cambia`, `evaluar_no_cambia` y `preparar_no_cambia`; teoremas `ModuloConsulta.preguntarTodas_no_cambia` y `porNodo_no_cambia`, `Consulta.lean`; teorema `ModuloAccion.preguntar_no_dispara`, `Accion.lean`.
- **CON-16.** Para toda consulta, si preguntar dice "miré todo" antes y después de cualquier secuencia de otras preguntas, entrega los mismos elementos las dos veces.
  - Cómo se comprobaría: **por propiedad**. Se pregunta, se hacen otras preguntas y se pregunta de nuevo. Sale de CON-2 y CON-15.
  - En Lean: teorema `ModuloConsulta.preguntar_no_cambia_la_respuesta`, `Consulta.lean`.

### Lo que el módulo no hace nunca

- **CON-17.** Ninguna operación recibe ni entrega un modelo de documento o un documento.
  - Cómo se comprobaría: **no se puede con un test**. Es una condición sobre la forma de la interfaz.
  - En Lean: por la forma de la operación. El contrato vale para cualquier lenguaje y cualquier clase de cosa hallada: no nombra modelos ni documentos.

"No escribe", "no arregla" y "no dispara nada" son CON-15.

## Implementaciones que no cumplen

- La que escribe o arregla al preguntar: CON-15. Está demostrado.
- La que entrega cosas que el modelo no halla: CON-1.
- La que responde siempre "miré todo y no hay nada": CON-2. Está demostrado.
- La que entrega algo y además dice que no miró: CON-3.
- La que responde siempre "no pude mirar": CON-10 con CON-4. Está demostrado.
- La que no mira una parte y no la avisa, o dice "miré todo" con un aviso de algo sin mirar:
  CON-18.
- La que dice "no se pudo mirar" sin decir por qué: CON-19.
- La que dice siempre "se cumple", siempre "no se cumple" o siempre "no se pudo mirar": CON-7,
  CON-8.

## Decisiones pendientes

Ninguna de las tres está en `docs/spec/lean/README.md`.

- **Cómo se guarda una consulta.** Tres caminos. El que el spec eligió mientras tanto: un
  texto declarado sobre el nodo, que el lenguaje lee. Otro: un dicho propio del núcleo para
  "este nodo lleva esta consulta". El tercero: la consulta entera como nodos y relaciones. El
  tercero es lo que de verdad pide el principio 4, porque con un texto la consulta está en la
  red pero la red no puede recorrerla ni relacionarla por dentro. Afecta a CON-11, CON-12,
  CON-13 y CON-14.
- **Qué es evaluar una condición.** El spec eligió: cumplir es hallar al menos uno. Es de quien
  tradujo; `docs/spec/mecanismos/modulos.md` solo nombra la operación. Afecta a CON-7, CON-8 y
  CON-9.
- **Preparar.** El spec lo sumó (coordinación, 2026-11-30). `docs/spec/mecanismos/modulos.md`
  no lo nombra. Afecta a CON-4, CON-8 y CON-10.

## Abierto

- **El orden y las repeticiones de una respuesta.** No cuentan.
- **Quién puede cambiar la consulta de un nodo.** Hoy, cualquiera que pueda declarar un texto
  sobre él.
- **Cuándo el propio lenguaje dice "miré una parte".** El alcance del modelo es parte de la
  definición del lenguaje. Solo se le exige ser honesto.
- **Cuál es el lenguaje.** Hay una propuesta de que sea Datalog
  (`docs/spec/mecanismos/modelo-semantico-comparacion.md`); estos invariantes no dependen de
  eso.
- **Una consulta que cruza stores.**
- **Qué pasa fuera de un estado listo.** El motor puede decir menos que el modelo. No está
  dicho cuánto menos. Que diga por qué con un aviso sí está dicho para preguntar (CON-18) y para
  evaluar (CON-19, el primer aviso); que haya un aviso por cada cosa que faltó, en evaluar, solo
  vale en un estado listo.
- **Clasificar los avisos.** Consulta entrega avisos sin clase. Ponerles clase es de quien
  expone la operación, con Errores y hallazgos.
- **Cuándo deja de estar listo un estado.** Después de una operación de Grafo el índice puede
  quedar atrás. No está dicho si hay que preparar de nuevo.
