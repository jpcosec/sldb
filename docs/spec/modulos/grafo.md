# Módulo Grafo

Estado: borrador, sin aprobar. Fecha: 2026-11-30. Es el spec del módulo, no del código de hoy.
Una forma de comprobarlo está en `docs/spec/lean/SldbSpec/Modulos/Grafo.lean`.

## Qué hace

Guarda nodos, relaciones y hechos dentro de un store, con su identidad, su autor y cómo se
supo cada cosa. Es solo significado.

## Qué no hace

- No conoce fuentes, archivos ni árboles. Un ancla, para él, es un dato que guarda.
- No pone nombres: no trae clases, ejes ni tipos de relación.
- No decide si algo es cierto, ni qué se sigue de un cambio.
- No habla con el disco ni con git: lo hace por Puertos.

## Entradas y salidas

Hay una sola forma de cambiar el grafo: aplicar una operación del conjunto cerrado. Son doce.
Y una forma de leerlo: ver. Preguntar es de Consulta.

Una operación que no cumple su condición no hace nada: el grafo queda exactamente igual.
Informarlo como hallazgo es de quien la expone.

Las condiciones salen del modelo del módulo, `docs/spec/lean/SldbSpec/Operaciones.lean`.

| Operación | Recibe | Entrega | Qué cambia |
|---|---|---|---|
| crear un nodo | autor. Condición: el autor no es un cálculo | el grafo con un nodo nuevo y el hecho declarado de quién lo creó; o el grafo exactamente igual si no cumple la condición | el grafo |
| anclar | autor, dónde, contenido, huella, regla. Condición: el autor no es un cálculo | el grafo con un nodo nuevo, su ancla, el hecho observado de lo que se vio y el hecho declarado de quién lo creó; o el grafo exactamente igual si no cumple la condición | el grafo |
| relacionar | autor, tipo, origen, destino. Condición: el autor no es un cálculo, y el tipo, el origen y el destino son nodos que existen | el grafo con una relación nueva y el hecho declarado de quién la declaró; o el grafo exactamente igual si no cumple la condición | el grafo |
| decir | autor, sujeto, si es propuesta, texto. Condición: el sujeto existe; y si no es propuesta, el autor no es un cálculo | el grafo con un hecho declarado o propuesto que lleva ese texto; o el grafo exactamente igual si no cumple la condición | el grafo |
| retirar | autor, sujeto. Condición: el sujeto existe y el autor no es un cálculo | el grafo con un hecho declarado que dice "retirado"; o el grafo exactamente igual si no cumple la condición | el grafo |
| notar un cambio | autor, nodo, huella nueva o "desapareció". Condición: el nodo existe, tiene un ancla vigente, y la huella nueva no es la de esa ancla | el grafo con un hecho observado que dice el cambio; o el grafo exactamente igual si no cumple la condición | el grafo |
| anclar de nuevo | autor, nodo, dónde, contenido, huella, regla, motivo. Condición: el nodo existe y el autor no es un cálculo | el grafo con un ancla más para ese nodo, el hecho observado de lo que se vio y el hecho declarado de quién y por qué; o el grafo exactamente igual si no cumple la condición | el grafo |
| aceptar | autor, propuesta. Condición: la propuesta está en el grafo, es una propuesta, y el autor no es un cálculo | el grafo con un hecho declarado por quien acepta; la propuesta queda; o el grafo exactamente igual si no cumple la condición | el grafo |
| actuar | regla, sujeto, texto. Condición: alguien creó el nodo de la regla, la regla no está retirada y el sujeto existe | el grafo con una propuesta firmada por quien creó la regla; o el grafo exactamente igual si no cumple la condición | el grafo |
| descartar | propuesta. Condición: está en el grafo y es una propuesta | el grafo sin esa propuesta; o el grafo exactamente igual si no cumple la condición | el grafo |
| limpiar lo calculado | nada. Sin condición | el grafo sin sus hechos calculados | el grafo |
| rehacer lo calculado | un cálculo. Sin condición | el grafo con los hechos calculados que ese cálculo deriva, en lugar de los que había | el grafo |
| ver | nada | el estado, leído como grafo del modelo: nodos, relaciones, hechos, anclas, la identidad libre y el reloj | nada |

### Lo que toda operación hace además

Una operación que se aplica avanza el reloj del grafo. Las nueve primeras gastan además una
identidad. Una que no cumple su condición no gasta identidad ni avanza el reloj.

### Sujeto, hecho y cálculo

Un **sujeto** es un nodo o una relación. Existe si está en el grafo.

Un **hecho** dice algo de un sujeto. Lleva autor, fecha y cómo se supo: observado, declarado,
propuesto o calculado.

Un **cálculo** saca hechos calculados del grafo. Mira nodos, relaciones, anclas y hechos, pero
no lo que ya estaba calculado. Lo que saca habla de cosas que existen y lo firma un cálculo.

El **ancla vigente** de un nodo es la más nueva de sus anclas.

## Qué necesita de otros

| De quién | Qué necesita | Qué da por cumplido |
|---|---|---|
| Puertos | motor: guardar y motor: leer; identidades: nueva; reloj: ahora | no está dicho en el contrato. Para que valgan GRA-23 y GRA-27 hace falta PUE-27 (ninguna identidad se entrega dos veces). Para que el reloj del grafo avance hace falta PUE-26 (cada instante es mayor que los anteriores). El modelo no usa a Puertos: lleva su propio contador y su propio reloj |
| Quien llama a anclar y a anclar de nuevo | el contenido y la huella de lo que hay afuera | nada. Grafo guarda lo que le pasan y no lo comprueba. Quien lo cumple es Anclaje (ANC-1, ANC-7) |
| Quien llama a rehacer lo calculado | un cálculo que no mira lo calculado, habla de cosas que existen y firma como cálculo | no está dicho de qué módulo son los cálculos |

## Invariantes

En `En Lean:` los archivos `Pasos.lean`, `P1_Relaciones.lean`, `P3_Identidad.lean`,
`P4_Accion.lean`, `P6_Autoria.lean` y `P7_NadaSeBorra.lean` son del spec general y están en
`docs/spec/lean/SldbSpec/`. Dicen algo del modelo. Una implementación lo hereda por GRA-2.

### De cada operación

- **GRA-1.** Para todo store recién creado, ver entrega un grafo sin nada: ni nodos, ni relaciones, ni hechos, ni anclas, ni clases, ni tipos de relación.
  - Cómo se comprobaría: **por propiedad**. Se crea un store y se mira.
  - En Lean: ley `ModuloGrafo.Cumple.nace_vacio`, `Grafo.lean`.
- **GRA-2.** Para todo estado y toda operación, aplicar la operación y después ver entrega lo mismo que ver y después aplicar la operación en el modelo.
  - Cómo se comprobaría: **por comparación**. Se corre la misma secuencia de operaciones en el modelo y en el motor, y se compara lo que se ve después de cada una.
  - En Lean: ley `ModuloGrafo.Cumple.fiel`; teoremas `ModuloGrafo.ver_pasos` y `ver_desde_vacio`, `Grafo.lean`.
- **GRA-3.** Para toda operación de las nueve primeras que no cumple su condición, el grafo queda exactamente igual: mismos nodos, relaciones, hechos y anclas, misma identidad libre y mismo reloj.
  - Cómo se comprobaría: **por propiedad**. Se generan operaciones que no cumplen su condición y se compara lo que se ve antes y después.
  - En Lean: teorema `sin_delta_no_cambia`, `Pasos.lean`.
- **GRA-4.** Para todo autor que es un cálculo, crear un nodo, anclar, relacionar, retirar, anclar de nuevo, aceptar y decir sin que sea propuesta dejan el grafo exactamente igual.
  - Cómo se comprobaría: **por propiedad**. Se intenta cada una con un cálculo de autor. Sale de GRA-3.
  - En Lean: teorema `calculo_no_declara`, `P6_Autoria.lean`, para decir. Para las demás, la condición está en `OpSuma.delta`, `Operaciones.lean`, y no hay un teorema por cada una.
- **GRA-5.** Para toda relación cuyo tipo, origen o destino no es un nodo que existe, relacionar deja el grafo exactamente igual.
  - Cómo se comprobaría: **por propiedad**. Se relaciona con identidades que no existen. Sale de GRA-3.
  - En Lean: ley `OpSuma.delta` (la definición de la operación en el modelo), `Operaciones.lean`. No hay un teorema solo para este caso.
- **GRA-6.** Para todo sujeto que no existe, decir y retirar dejan el grafo exactamente igual.
  - Cómo se comprobaría: **por propiedad**. Sale de GRA-3.
  - En Lean: ley `OpSuma.delta` (la definición de la operación en el modelo), `Operaciones.lean`. No hay un teorema solo para este caso.
- **GRA-7.** Para todo nodo sin ancla, notar un cambio deja el grafo exactamente igual.
  - Cómo se comprobaría: **por propiedad**. Sale de GRA-3.
  - En Lean: teorema `sin_ancla_no_siente`, `P3_Identidad.lean`.
- **GRA-8.** Para todo nodo anclado, notar un cambio con la misma huella que su ancla vigente deja el grafo exactamente igual.
  - Cómo se comprobaría: **por propiedad**. Sale de GRA-3.
  - En Lean: teorema `misma_huella_no_es_cambio`, `P3_Identidad.lean`.
- **GRA-9.** Para todo hecho que no es una propuesta del grafo, aceptar y descartar dejan el grafo exactamente igual.
  - Cómo se comprobaría: **por propiedad**. Se intenta aceptar y descartar un hecho declarado, y uno que no está.
  - En Lean: teorema `aceptar_solo_propuestas`, `P6_Autoria.lean`, para aceptar. Para descartar, la condición está en `Grafo.paso`, `Operaciones.lean`, sin teorema.
- **GRA-10.** Para toda regla que nadie creó, y para toda regla retirada, actuar deja el grafo exactamente igual.
  - Cómo se comprobaría: **por propiedad**. Sale de GRA-3.
  - En Lean: teoremas `sin_autor_no_actua` y `retirada_no_actua`, `P4_Accion.lean`.
- **GRA-11.** Después de crear un nodo con un autor que no es un cálculo, hay un nodo más y queda dicho quién lo creó.
  - Cómo se comprobaría: **por propiedad**. Se crea y se mira.
  - En Lean: teorema `regla_es_nodo`, `P4_Accion.lean`.
- **GRA-12.** Después de anclar con un autor que no es un cálculo, hay un nodo más y ninguna relación más, y el ancla vigente de ese nodo guarda el dónde, el contenido, la huella y la regla que se pasaron.
  - Cómo se comprobaría: **por propiedad**. Se ancla y se mira.
  - En Lean: teorema `anclar_un_nodo`, `P3_Identidad.lean`.
- **GRA-13.** Después de anclar de nuevo, los nodos son los mismos, el nodo tiene un ancla más y queda declarado quién lo hizo y por qué.
  - Cómo se comprobaría: **por propiedad**.
  - En Lean: teorema `reanclar_mismo_nodo`, `P3_Identidad.lean`.
- **GRA-14.** Después de notar un cambio, los nodos, las relaciones y las anclas son los mismos; a lo más hay un hecho observado más.
  - Cómo se comprobaría: **por propiedad**.
  - En Lean: teorema `notarCambio_solo_observa`, `P3_Identidad.lean`.
- **GRA-15.** Después de retirar un sujeto que existe, ningún hecho salió, hay un hecho declarado que dice "retirado" y el sujeto se ve retirado.
  - Cómo se comprobaría: **por propiedad**.
  - En Lean: teorema `retirar_se_ve`, `P7_NadaSeBorra.lean`.
- **GRA-16.** Después de aceptar una propuesta, la propuesta sigue en el grafo y hay un hecho declarado más, firmado por quien aceptó.
  - Cómo se comprobaría: **por propiedad**.
  - En Lean: teorema `aceptar_no_reescribe`, `P6_Autoria.lean`.
- **GRA-17.** Después de actuar, a lo más hay un hecho más: una propuesta firmada por quien creó la regla.
  - Cómo se comprobaría: **por propiedad**.
  - En Lean: teoremas `actuar_delta` y `actuar_autor`, `P4_Accion.lean`.
- **GRA-18.** Después de limpiar lo calculado, y después de rehacerlo, lo observado, lo declarado y lo propuesto son los mismos, y también los nodos, las relaciones y las anclas.
  - Cómo se comprobaría: **por propiedad**. Se compara todo lo que no es calculado antes y después.
  - En Lean: teoremas `limpiar_conserva`, `recalcular_conserva` y `recalcular_conserva_resto`, `P7_NadaSeBorra.lean`.
- **GRA-19.** Para todo cálculo, limpiar lo calculado y rehacerlo da los mismos hechos que rehacerlo directamente, y rehacer dos veces da lo mismo que una.
  - Cómo se comprobaría: **por propiedad**. Se rehace, se limpia, se rehace y se comparan los hechos.
  - En Lean: teoremas `limpiar_y_recalcular` y `recalcular_idempotente`, `P7_NadaSeBorra.lean`.

### Para cualquier secuencia de operaciones

- **GRA-20.** Para toda secuencia de operaciones desde un store nuevo, lo que se ve es un grafo bien formado: las relaciones unen nodos que existen, las anclas atan nodos que existen, y todo hecho habla de algo que existe.
  - Cómo se comprobaría: **por propiedad**. Se generan secuencias y se revisa lo que se ve. Un test ve secuencias finitas, no todas.
  - En Lean: teorema `ModuloGrafo.alcanzable_bien`, `Grafo.lean`.
- **GRA-21.** Para toda secuencia de operaciones desde un store nuevo, ningún hecho declarado está firmado por un cálculo.
  - Cómo se comprobaría: **por propiedad**. Se generan secuencias, con cálculos de autor entre medio.
  - En Lean: teorema `ModuloGrafo.alcanzable_autoria`, `Grafo.lean`.
- **GRA-22.** Para toda secuencia de operaciones desde un store nuevo, toda relación tiene un hecho declarado que dice quién la declaró.
  - Cómo se comprobaría: **por propiedad**.
  - En Lean: teorema `ModuloGrafo.alcanzable_relsDeclaradas`, `Grafo.lean`.
- **GRA-23.** Para toda secuencia de operaciones desde un store nuevo, no hay dos nodos con la misma identidad.
  - Cómo se comprobaría: **por propiedad**.
  - En Lean: teorema `desde_vacio_unicos`, `P3_Identidad.lean`.
- **GRA-24.** Una relación solo aparece con relacionar, y un ancla solo aparece con anclar o con anclar de nuevo.
  - Cómo se comprobaría: **por propiedad**. Después de cada operación de otra clase se cuentan relaciones y anclas.
  - En Lean: teoremas `relacion_solo_por_relacionar`, `P1_Relaciones.lean`, y `anclas_solo_por_anclaje`, `P3_Identidad.lean`.

### Lo que el módulo no hace nunca

- **GRA-25.** Ninguna operación quita un nodo.
  - Cómo se comprobaría: **por propiedad**. Después de cada operación, todo nodo de antes sigue. Que valga para todas las secuencias no se puede con un test.
  - En Lean: teorema `ModuloGrafo.no_quita_nodos`, `Grafo.lean`.
- **GRA-26.** Ninguna operación quita un hecho observado o declarado.
  - Cómo se comprobaría: **por propiedad**. Después de cada operación, también descartar, limpiar y rehacer, todo hecho observado o declarado de antes sigue.
  - En Lean: teorema `ModuloGrafo.no_quita_firmes`, `Grafo.lean`.
- **GRA-27.** Ninguna operación reutiliza una identidad, y ninguna crea más de un nodo.
  - Cómo se comprobaría: **por propiedad**. Todo nodo nuevo lleva una identidad que no estaba.
  - En Lean: teoremas `identidad_no_se_reutiliza`, `paso_nodo_nuevo` y `paso_a_lo_mas_un_nodo`, `P3_Identidad.lean`.
- **GRA-28.** Ninguna operación quita un ancla.
  - Cómo se comprobaría: **por propiedad**. Después de cada operación, toda ancla de antes sigue.
  - En Lean: teorema `paso_anclas`, `P3_Identidad.lean`.
- **GRA-29.** Ninguna operación mira afuera: con la misma secuencia de operaciones se ve lo mismo, sea cual sea el contenido de las fuentes.
  - Cómo se comprobaría: **por propiedad**. Se corre la misma secuencia con dos afueras distintos y se compara lo que se ve.
  - En Lean: por la forma de la operación. Una operación recibe solo el grafo y sus datos: no tiene por dónde abrir una fuente. Eso no dice nada de un motor real.
- **GRA-30.** Ver no cambia nada: después de ver, lo que se ve es igual.
  - Cómo se comprobaría: **por comparación**. Se mira dos veces seguidas y se compara.
  - En Lean: por la forma de la operación. Ver entrega un grafo y no un estado nuevo. Eso no dice nada de un motor real.

## Implementaciones que no cumplen

- La que trae clases o tipos de relación ya puestos en un store nuevo: GRA-1.
- La que dice que aplicó una operación y no guarda nada: GRA-2.
- La que gasta una identidad o avanza el reloj cuando la operación no se hizo: GRA-3.
- La que deja una relación hacia un nodo que no existe: GRA-5, GRA-20.
- La que deja que un cálculo declare: GRA-4, GRA-21.
- La que borra un nodo o un hecho declarado al retirar: GRA-15, GRA-25, GRA-26.
- La que al aceptar reescribe la propuesta: GRA-16.
- La que reutiliza la identidad de un nodo: GRA-23, GRA-27.
- La que al notar un cambio toca relaciones o anclas: GRA-14.

## Decisiones pendientes

Los números son los de `docs/spec/lean/README.md`. Ahí están las 24. Aquí van solo las que
tocan una operación o un invariante de este módulo.

- **4. ¿Un cálculo puede observar?** El spec eligió que sí: notar un cambio no pide que el
  autor no sea un cálculo. Afecta a la condición de notar un cambio y a GRA-4.
- **5. ¿Una acción del sistema puede declarar?** El spec eligió que no: actuar solo propone.
  Afecta a GRA-17.
- **6. ¿Quién firma lo que calcula una regla?** El spec eligió: quien creó la regla. Afecta a
  GRA-17.
- **7. ¿Retirar es definitivo?** El spec eligió que sí. Afecta a GRA-15 y GRA-26.
- **12. ¿El núcleo conoce "retirado" y "cambió afuera"?** El spec eligió que sí: son las
  operaciones retirar y notar un cambio. Afecta a GRA-14 y GRA-15.
- **13. La limpieza que quita nodos sin apoyo.** El spec eligió no tenerla. Choca con GRA-25 y
  GRA-26.
- **14. La huella, ¿es función del contenido y de la regla, o la trae el sensor?** En Grafo la
  trae quien llama. Afecta a GRA-8 y GRA-12.
- **15. Si lo de afuera vuelve a lo que se vio, ¿se anula el cambio?** El spec eligió que no.
  Afecta a GRA-8 y GRA-14.
- **16. ¿Qué hace de un nodo una regla?** El spec eligió: cualquier nodo con creador puede
  actuar. Afecta a GRA-10 y GRA-17.
- **17. Descartar una propuesta no tiene autor ni deja rastro, y aceptar la conserva.** Así
  está hoy: se puede aceptar dos veces. Afecta a GRA-9 y GRA-16.
- **18. ¿Un cálculo puede leer lo que otro calculó?** El spec eligió que no. Afecta a GRA-19.
- **19. Los hechos no tienen identidad.** Aceptar y descartar los nombran por su valor. Afecta
  a GRA-9 y GRA-16.
- **20. ¿Sobre algo retirado se puede seguir relacionando, anclando o notando cambios?** El
  spec eligió que sí: ninguna condición mira si el sujeto está retirado, salvo la regla en
  actuar. Afecta a GRA-5, GRA-6 y GRA-10.
- **21. ¿Aceptar y retirar los puede hacer un agente, o solo una persona?** El spec eligió los
  dos: la condición solo pide que no sea un cálculo. Afecta a GRA-4.

## Abierto

- Stores: un nombre vale en su store, y relaciones entre stores.
- Qué pide a Puertos, con precisión: está en `docs/spec/modulos/puertos.md`. El contrato de
  Grafo no lo toma.
- **Actuar y su "efecto".** El texto anterior de esta página decía que actuar recibe "regla,
  efecto, sujeto, texto". En el modelo recibe regla, sujeto y texto: no hay efecto, porque una
  regla solo propone (decisión 5).
- **No hay un invariante por cada fila de la tabla.** Decir, descartar y relacionar no tienen
  un teorema que diga qué queda cuando sí se hacen. Lo cubre GRA-2.
- **Toda observación tiene su sensor** (`desde_vacio_observadoConAncla`, en
  `docs/spec/lean/SldbSpec/P3_Identidad.lean`) y **anclar dos veces lo mismo da dos nodos**
  (`anclar_igual_no_une`, en `docs/spec/lean/SldbSpec/P1_Relaciones.lean`) están probados
  sobre el modelo. Esta página no los decía y no se sumaron como invariantes del módulo.
- **Informar una operación que no se hizo.** Es de quien expone la operación, con Errores y
  hallazgos. No está dicho qué módulo es ese.
