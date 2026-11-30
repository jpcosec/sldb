# Módulo Acción

Estado: borrador, sin aprobar. Fecha: 2026-11-30. Es el spec del módulo, no del código de hoy.
Una forma de comprobarlo está en `docs/spec/lean/SldbSpec/Modulos/Accion.lean`.

Casi todo este módulo está sin definir. Qué es un hook está propuesto en
`docs/spec/abiertos/hooks.md` y no está aprobado. Aquí se fija el mínimo que el principio 4 ya
dice, y el resto queda en "Abierto".

## Qué hace

Ejecuta una regla: lee del grafo qué condición lleva, la evalúa, y deja una propuesta sobre
cada cosa que la condición halla. La propuesta la firma quien creó la regla.

## Qué no hace

- No declara. Una regla solo propone.
- No recibe de quien llama sobre qué actuar ni qué decir. Eso sale del grafo.
- No actúa sobre algo que su condición no halló.
- No corre porque alguien preguntó.
- No decide qué reglas hay. Las declara cada proyecto.

## Entradas y salidas

| Operación | Recibe | Entrega | Qué cambia |
|---|---|---|---|
| ejecutar una regla | el nodo de la regla | un reporte de cómo terminó: se hizo, no hacía falta o no se hizo, con sus avisos. Si se hizo, queda en el grafo una propuesta por cada cosa que su condición halla, firmada por quien creó la regla. Si no se hizo o no hacía falta, el grafo queda igual | el grafo: solo hechos propuestos |

Las tres maneras de terminar:

- **No se hizo**, con un aviso que dice por qué: el nodo no lleva una regla o está retirada; la
  condición no se pudo mirar entera y no halló nada; o la regla no tiene quién la creó.
- **No hacía falta**: la condición miró todo y no halló nada.
- **Se hizo**: en otro caso.

"Reporte" y "aviso" son del vocabulario base de Errores y hallazgos. Un aviso es un hallazgo
sin clase: Acción no lo clasifica, lo clasifica quien expone.

### Qué lleva una regla

Una regla es un nodo que lleva una consulta guardada, como cualquier eje
(`docs/spec/modulos/consulta.md`). De lo guardado salen dos cosas: la condición, que es una
consulta que entrega sobre qué actuar, y el texto que la regla propone sobre cada caso.

### Qué trae un lenguaje de reglas

Un lenguaje de consultas que hallan sujetos, y qué texto propone cada regla.

## Qué necesita de otros

| De quién | Qué necesita | Qué da por cumplido |
|---|---|---|
| Errores y hallazgos | el vocabulario base: cómo termina una operación (reporte) y aviso | que un reporte "no se hizo" sin aviso no se puede dar por bueno (ACC-14). No usa ningún invariante de ese módulo por su identificador |
| Consulta | la consulta que el nodo de la regla lleva, lo que su condición halla, y cuándo el estado está listo | CON-11 y CON-12 (la regla sale de un texto declarado y lo calculado no la cambia). CON-10, para que haya un estado listo y valga ACC-7. CON-15, para ACC-10. Que una condición que no se pudo mirar no entrega nada (la honestidad de la respuesta), para ACC-9 |
| Sostén | una condición puede preguntar por el estado de un nodo ("si quedó suelto, proponer que se revise") | SOS-15, para ACC-10. Ningún otro invariante de aquí usa uno de Sostén. No está dicho cómo pregunta una consulta por un estado de Sostén |
| Grafo | ver, quién creó un nodo, si algo está retirado, y decir como propuesta | GRA-3 y GRA-6 (decir sobre algo que no existe no hace nada). Ningún invariante de aquí pone GRA-2 como condición |
| El lenguaje de reglas | la condición y el texto de cada regla. Llega como parámetro | no está dicho de qué módulo es |
| Quien llama | que pida ejecutar. Aquí solo existe "ejecutar ahora" | no está dicho qué módulo llama ni cuándo |

## Invariantes

En `En Lean:` los nombres son de `Accion.lean`. El contrato es `ModuloAccion.Cumple`.
"Una regla actúa" es de Acción: leer quién creó la regla, comprobar que no está retirada, y
decir como propuesta con ese autor (`Grafo.actuar`). Antes era una operación de Grafo, en un
archivo que ya no existe. En el modelo, cómo termina ejecutar lo dice `LenguajeReglas.reporta`.

### De cada operación

- **ACC-1.** Para todo nodo que no lleva una regla, después de ejecutar lo que se ve del grafo es igual.
  - Cómo se comprobaría: **por propiedad**. Se ejecuta un nodo cualquiera y se compara lo que se ve antes y después.
  - En Lean: ley `ModuloAccion.Cumple.sin_regla`, `Accion.lean`.
- **ACC-2.** Para todo nodo que lleva una regla, ejecutar deja lo mismo que, en el modelo, actuar con el texto de la regla sobre una lista de sujetos; todos esos sujetos los halla la condición; y en un estado listo son todos los que la condición halla.
  - Cómo se comprobaría: **por comparación**. Se arma el mismo grafo en el modelo y en el motor, con una regla guardada; se prepara; se ejecuta la regla en los dos lados; y se comparan las propuestas.
  - En Lean: ley `ModuloAccion.Cumple.con_regla`, `Accion.lean`.
- **ACC-3.** Después de ejecutar, los nodos, las relaciones y las anclas son los mismos, y ningún hecho de antes salió.
  - Cómo se comprobaría: **por propiedad**. Se compara lo que se ve antes y después. Sale de ACC-1 y ACC-2.
  - En Lean: teorema `ModuloAccion.ejecutar_conserva`, `Accion.lean`.
- **ACC-4.** Después de ejecutar, todo hecho nuevo es una propuesta, la firma quien creó la regla, lleva el texto de la regla y habla de algo que la condición halla.
  - Cómo se comprobaría: **por propiedad**. Se revisan uno por uno los hechos nuevos. Sale de ACC-2 y depende de ACC-13.
  - En Lean: teorema `ModuloAccion.lo_nuevo_es_propuesta`, `Accion.lean`.
- **ACC-5.** Para toda regla retirada, después de ejecutar lo que se ve del grafo es igual.
  - Cómo se comprobaría: **por propiedad**. Se retira la regla y se ejecuta. Depende de ACC-12.
  - En Lean: teorema `ModuloAccion.retirada_no_ejecuta`, `Accion.lean`.
- **ACC-6.** Para toda regla cuya condición no halla nada, después de ejecutar lo que se ve del grafo es igual.
  - Cómo se comprobaría: **por propiedad**. Sale de ACC-2.
  - En Lean: teorema `ModuloAccion.sin_hallazgos_no_actua`, `Accion.lean`.
- **ACC-7.** Para todo estado listo, toda regla que alguien creó y cada cosa que su condición halla y que existe, después de ejecutar hay una propuesta nueva sobre esa cosa, firmada por quien creó la regla.
  - Cómo se comprobaría: **por propiedad**. Se prepara, se ejecuta y se busca una propuesta por cada cosa hallada. Sale de ACC-2.
  - En Lean: teorema `ModuloAccion.listo_actua`, `Accion.lean`.
- **ACC-8.** Para toda regla que nadie creó, después de ejecutar no hay ningún hecho nuevo.
  - Cómo se comprobaría: **por propiedad**. Depende de ACC-12.
  - En Lean: teorema `sin_autor_no_actua`, `Accion.lean`, por la ley `ModuloAccion.Cumple.con_regla`. No hay un teorema del módulo solo para este caso.
- **ACC-9.** Para toda regla cuya condición no se pudo mirar, después de ejecutar lo que se ve del grafo es igual.
  - Cómo se comprobaría: **por propiedad**. Se arma una condición que no se puede mirar y se ejecuta.
  - En Lean: teorema `ModuloAccion.sin_mirar_no_actua`, `Accion.lean`: en un estado listo, ejecutar reporta "no se hizo" con su aviso y lo que se ve queda igual. Usa que una condición que no se pudo mirar no entrega nada. (Antes decía "sin respaldo".)

Una regla actúa (eran invariantes de Grafo):

- **ACC-12.** Para toda regla que nadie creó, y para toda regla retirada, actuar deja el grafo exactamente igual. (Era GRA-10.)
  - Cómo se comprobaría: **por propiedad**. Se hace actuar un nodo sin creador y una regla retirada, y se compara lo que se ve.
  - En Lean: teoremas `sin_autor_no_actua` y `retirada_no_actua`, `Accion.lean`.
- **ACC-13.** Después de actuar, a lo más hay un hecho más: una propuesta firmada por quien creó la regla. Y no hay ninguno solo cuando la regla no tiene creador, está retirada o el sujeto no existe. (Era GRA-17.)
  - Cómo se comprobaría: **por propiedad**. Depende de GRA-6.
  - En Lean: teoremas `actuar_casos` y `actuar_autor`, `Accion.lean`.

Lo que dice cómo terminó:

- **ACC-14.** Después de ejecutar, el reporte es uno de tres (se hizo, no hacía falta, no se hizo), y un "no se hizo" trae al menos un aviso que dice por qué.
  - Cómo se comprobaría: **por propiedad**. Se ejecuta con reglas de cada tipo (sin regla, retirada, sin creador, con condición que no se pudo mirar) y se revisa el reporte.
  - En Lean: ley `ModuloAccion.Cumple.reporta_bien` (dice `Reporte.Bien`, de `Hallazgos.lean`) y teorema `LenguajeReglas.reporta_bien` para el modelo, `Accion.lean`.
- **ACC-15.** Para todo estado y regla, si ejecutar no reporta "se hizo", lo que se ve del grafo es igual.
  - Cómo se comprobaría: **por comparación**. Se compara lo que se ve antes y después de cada ejecución que no reportó "se hizo". Sale de ACC-14 y del modelo.
  - En Lean: ley `ModuloAccion.Cumple.callado_no_cambia` y teorema `LenguajeReglas.callado_no_cambia` para el modelo, `Accion.lean`. Usa `actuarSobre_sin_creador` para la regla sin creador.
- **ACC-16.** Para todo estado listo, ejecutar reporta lo mismo que el modelo (`LenguajeReglas.reporta`) sobre lo que se ve.
  - Cómo se comprobaría: **por comparación**. Se prepara, se ejecuta en el modelo y en el motor, y se compara el reporte.
  - En Lean: ley `ModuloAccion.Cumple.listo_reporta`, `Accion.lean`.

### Para cualquier secuencia de operaciones

- **ACC-10.** Después de cualquier pregunta a Consulta (preguntar, evaluar) o a Sostén (sus tres preguntas), los hechos del grafo son los mismos: ninguna regla corrió.
  - Cómo se comprobaría: **por comparación**. Con reglas guardadas en el grafo, se pregunta y se comparan los hechos antes y después. Depende de CON-15 y SOS-15.
  - En Lean: teorema `ModuloAccion.preguntar_no_dispara`, `Accion.lean`.

### Lo que el módulo no hace nunca

- **ACC-11.** Ninguna operación recibe de quien llama sobre qué actuar ni qué decir.
  - Cómo se comprobaría: **no se puede con un test**. Es una condición sobre la forma de la interfaz. Lo que sí se comprueba es ACC-4.
  - En Lean: por la forma de la operación. Ejecutar recibe el nodo de la regla y nada más.

"No declara" y "no actúa sobre algo que su condición no halló" son ACC-4. "No corre porque
alguien preguntó" es ACC-10.

## Implementaciones que no cumplen

- La que actúa con una regla que no está en el grafo: ACC-1.
- La que dice algo que le pasaron por fuera: ACC-4, ACC-11.
- La que actúa sin mirar la condición: ACC-2, ACC-4.
- La que nunca hace nada: ACC-7. Está demostrado.
- La que no hace nada y no lo dice, o dice "no se hizo" sin un aviso: ACC-14.
- La que cambia el grafo y reporta "no se hizo" o "no hacía falta": ACC-15.
- La que declara, o firma con otro autor: ACC-4. Está demostrado que un hecho nuevo que no
  sale de la regla no cumple.

## Decisiones pendientes

Los números son los de `docs/spec/lean/README.md`.

- **5. ¿Una acción del sistema puede declarar?** El spec eligió que no: una regla solo
  propone. Entonces, sin una persona o un agente que acepte, el sistema no corrige nada
  declarado. `docs/spec/principios/criterios.md` rechaza "un sistema que solo avisa y nunca
  puede corregir". Si corregir exige declarar, hay que decir quién firma y dentro de qué
  alcance. Afecta a ACC-4 y ACC-7.
- **16. ¿Qué hace de un nodo una regla?** El spec eligió: que lleve una consulta guardada como
  texto. El principio 4 pide más: que la regla esté en la red como nodos y relaciones. Afecta
  a ACC-1 y ACC-2.
- **Sobre qué actúa una regla** (coordinación, 2026-11-30; sin número). El spec eligió: sobre
  cada cosa que su condición halla. La otra opción es un sujeto fijo escrito en la regla.
  Afecta a ACC-2, ACC-4, ACC-6 y ACC-7.
- **6. ¿Quién firma lo que calcula una regla?** El spec eligió: lo que una regla deja es una
  propuesta de quien la creó. Lo calculado lo produce un cálculo y lo firma un cálculo. Afecta
  a ACC-4.
- **1. ¿La duda es del nodo o del hecho?** De esto depende que un hecho pueda decir qué regla
  lo produjo. Hoy no lo dice: la propuesta la firma quien creó la regla, pero no dice cuál
  regla fue. Sin eso no se puede decir que una acción "se sostiene o cae como los demás"
  cuando su regla cae. Afecta a ACC-4.
- **22. Una regla que no pasa al editar, ¿impide escribir o deja un hallazgo?** Rechazar ya
  es una operación del modelo; falta unirla con una regla guardada. No afecta a ningún
  invariante de hoy.

## Abierto

- **Una regla en duda sigue actuando.** Solo una regla retirada se detiene (ACC-5). La duda no
  es falsedad. Sin decidir.
- **Qué dispara una acción.** Aquí solo existe "ejecutar ahora". Faltan los disparadores: se
  detectó un cambio, alguien pidió escribir, un nodo cambió de estado.
- **Antes y después, y rechazar una escritura.**
- **Las compuertas**: qué puede tocar una regla, y que no pueda más que quien la creó.
- **Lo ejecutable.** Correr algo por Puertos y anclar su resultado.
- **Si la condición miró solo una parte.** Aquí la regla actúa sobre lo que halló. Solo
  cuando no halló nada y no miró todo, reporta "no se hizo" con su aviso.
- **`con_regla` compara con igualdad exacta** lo que se ve después de ejecutar con lo que da
  el modelo. Tiene que pasar a "el mismo contenido" (salvo identidad, instante y orden), como
  Grafo. Mientras no pase, ACC-2 pide más de lo que un motor real puede dar.
- **Repetir.** Ejecutar dos veces la misma regla deja dos propuestas iguales salvo por la
  fecha.
- **Fuera de un estado listo** la regla puede actuar sobre menos de lo que su condición halla
  (ACC-2). No está dicho que lo informe.
- **Cuántas propuestas dejó.** El reporte dice cómo terminó y por qué no se hizo, pero no
  cuántas propuestas dejó.
