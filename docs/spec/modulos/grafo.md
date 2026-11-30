# Módulo Grafo

Estado: borrador, sin aprobar. Fecha: 2026-11-30. Es el spec del módulo, no del código de hoy.
Una forma de comprobarlo está en `docs/spec/lean/SldbSpec/Modulos/Grafo.lean`.

## Qué hace

Guarda nodos, relaciones y hechos dentro de un store, con su identidad, su autor y cómo se
supo cada cosa. Es solo significado.

## Qué no hace

- No conoce fuentes, archivos, árboles, anclas ni reglas. Lo que otro módulo necesita guardar
  en un nodo llega como una **carga**: un nombre de clase, unos textos y unos números. Grafo
  la guarda y la devuelve igual. No tiene ninguna operación que la lea.
- No pone nombres: no trae clases, ejes ni tipos de relación.
- No decide si algo es cierto, ni qué se sigue de un cambio.
- No ancla, no nota cambios y no hace actuar una regla. Anclar, notar un cambio y anclar de
  nuevo son de Anclaje. "Una regla actúa" es de Acción. Los dos las hacen con operaciones de
  Grafo.
- No garantiza que detrás de una observación haya un sensor. Acepta anotar una observación de
  cualquiera. Lo garantiza Anclaje, sobre las operaciones que el sistema expone (ANC-25).
- No habla con el disco ni con git: lo hace por Puertos.

## Entradas y salidas

Hay una sola forma de cambiar el grafo: aplicar una operación del conjunto cerrado. Son nueve.
Y una forma de leerlo: ver. Preguntar es de Consulta.

Una operación que no cumple su condición no hace nada: el grafo queda exactamente igual.
Y lo dice: toda operación entrega, además del grafo, un **reporte** de cómo terminó. Hay tres
maneras, las del vocabulario base de `docs/spec/modulos/errores-y-hallazgos.md`:

- **se hizo**: la operación cumplió su condición y cambió el grafo;
- **no hacía falta**: no había nada que hacer, y el grafo queda igual. Solo pasa al limpiar lo
  calculado cuando no hay nada calculado;
- **no se hizo**: la operación no cumplió su condición. El reporte trae al menos un aviso que
  dice por qué. El grafo queda igual.

El aviso es un hallazgo sin clase: Grafo no lo clasifica. Clasificarlo es de quien expone la
operación (Errores y hallazgos).

Las condiciones salen del modelo del módulo, `docs/spec/lean/SldbSpec/Operaciones.lean`. El
texto de cada aviso es la condición de la operación (`OpSuma.condicion`, `Pasos.lean`).

| Operación | Recibe | Entrega | Qué cambia |
|---|---|---|---|
| crear un nodo | autor. Condición: el autor no es un cálculo | el grafo con un nodo nuevo y el hecho declarado de quién lo creó, y la identidad del nodo; o el grafo exactamente igual y el reporte "no se hizo", con su aviso, si no cumple la condición | el grafo |
| relacionar | autor, tipo, origen, destino. Condición: el autor no es un cálculo, y el tipo, el origen y el destino son nodos que existen | el grafo con una relación nueva y el hecho declarado de quién la declaró, y la identidad de la relación; o el grafo exactamente igual y el reporte "no se hizo", con su aviso, si no cumple la condición | el grafo |
| decir | autor, sujeto, si es propuesta, texto. Condición: el sujeto existe; y si no es propuesta, el autor no es un cálculo | el grafo con un hecho declarado o propuesto que lleva ese texto; o el grafo exactamente igual y el reporte "no se hizo", con su aviso, si no cumple la condición | el grafo |
| anotar | autor, sujeto, si es observación, una carga. Condición: el sujeto existe; y si no es observación, el autor no es un cálculo | el grafo con un hecho observado o declarado que lleva esa carga, sin cambiarla; o el grafo exactamente igual y el reporte "no se hizo", con su aviso, si no cumple la condición | el grafo |
| retirar | autor, sujeto. Condición: el sujeto existe y el autor no es un cálculo | el grafo con un hecho declarado que dice "retirado"; o el grafo exactamente igual y el reporte "no se hizo", con su aviso, si no cumple la condición | el grafo |
| aceptar | autor, propuesta. Condición: la propuesta está en el grafo, es una propuesta, y el autor no es un cálculo | el grafo con un hecho declarado por quien acepta; la propuesta queda; o el grafo exactamente igual y el reporte "no se hizo", con su aviso, si no cumple la condición | el grafo |
| descartar | propuesta. Condición: está en el grafo y es una propuesta | el grafo sin esa propuesta; o el grafo exactamente igual y el reporte "no se hizo", con su aviso, si no cumple la condición | el grafo |
| limpiar lo calculado | nada. Sin condición | el grafo sin sus hechos calculados; o el grafo exactamente igual y el reporte "no hacía falta" si no había hechos calculados | el grafo |
| rehacer lo calculado | un cálculo. Sin condición | el grafo con los hechos calculados que ese cálculo deriva, en lugar de los que había; el reporte es siempre "se hizo" | el grafo |
| ver | nada | el estado, leído como grafo del modelo: nodos, relaciones y hechos. No lleva reporte: no es una operación que cambie algo | nada |

"Decir" son tres cosas: declarar, proponer, y anotar un dato que otro módulo trae. En el
modelo las dos primeras son `decir` y la tercera es `anotar`.

### Lo que toda operación hace además

Una operación que se aplica toma un instante nuevo, posterior a todos los anteriores. Las que
crean un nodo o una relación toman además una identidad nueva. Una que no cumple su condición
no toma ninguno de los dos.

En el modelo el instante y la identidad salen de dos contadores (`reloj` y `siguiente`). Un
motor los toma de sus puertos: la identidad y el instante de cada operación son los que
entregan el puerto de identidades y el de reloj (GRA-37). Por eso la comparación con el
modelo vale salvo renombrar. El modelo con sus contadores es el caso de los puertos de
referencia.

El reporte no depende de los contadores: es el mismo en el motor y en el modelo (GRA-2).

### Qué dejan en el grafo las operaciones de otros módulos

Los demás módulos dicen qué dejan sus operaciones en el grafo con una sola forma
(`ModuloGrafo.Deja`, `Grafo.lean`): el estado de después se ve como lo que deja una función
aplicada a lo que el estado de antes se veía, con alguna identidad libre y algún instante
libre, salvo el orden y las repeticiones. Para un motor atado a los puertos, esos dos los
dan PUE-27 y PUE-26. Así no imponen los contadores del modelo ni piden
una identidad o un instante concretos.

### Sujeto, hecho, carga y cálculo

Un **sujeto** es un nodo o una relación. Existe si está en el grafo.

Un **hecho** dice algo de un sujeto. Lleva autor, fecha y cómo se supo: observado, declarado,
propuesto o calculado. Lo que dice es una de cuatro cosas: un texto, "existe", "retirado", o
una carga.

Una **carga** es un dato de otro módulo: un nombre de clase, textos y números. Grafo no la
interpreta.

Un **cálculo** saca hechos calculados del grafo. Mira nodos, relaciones y hechos, pero no lo
que ya estaba calculado. Lo que saca habla de cosas que existen y lo firma un cálculo.

**Quién creó un nodo** es el autor del hecho declarado más viejo que dice que existe. Se elige
por instante, no por el lugar en una lista.

### El mismo grafo, salvo renombrar

Dos grafos son el mismo salvo renombrar si hay una correspondencia entre identidades y una
entre instantes tales que:

- la de identidades no junta dos identidades usadas;
- la de instantes conserva el orden de los hechos que no son calculados;
- con eso tienen los mismos nodos, las mismas relaciones y los mismos hechos, vistos como
  conjuntos: no importa el orden ni cuántas veces está cada uno.

No se comparan los contadores. La fecha de un hecho calculado tampoco: no se le cree. Una
carga pasa sin cambio: si guardara una identidad adentro, no se renombraría.

Está en `docs/spec/lean/SldbSpec/Equivalencia.lean` (`Grafo.Equiv`). "El mismo contenido" es
el caso sin renombrar: solo cambian el orden, las repeticiones y los contadores.

**Qué se conserva** por esa equivalencia: la estructura (los extremos de una relación son
nodos, todo hecho habla de algo que existe, una identidad nombra una sola relación), la
autoría, que toda relación tiene quién la declaró, que nada firme se pierde, lo que está
retirado y que lo calculado lo firma un cálculo.

**Qué no se conserva**:

- lo que habla de contadores: que toda identidad usada es menor que la siguiente libre, y que
  todo hecho es anterior al reloj. En un motor eso lo reemplazan los contratos de los puertos
  de identidades y de reloj;
- el orden de las listas ("lo más nuevo adelante");
- las repeticiones: el mismo nodo dos veces en una lista es el mismo conjunto de nodos.

Por eso "bien formado" entero no se conserva, y su parte de estructura sí. Hay un teorema con
un ejemplo de cada cosa que no se conserva.

## Qué necesita de otros

| De quién | Qué necesita | Qué da por cumplido |
|---|---|---|
| Errores y hallazgos | el vocabulario base: el reporte (se hizo, no hacía falta, no se hizo), el aviso y la regla de que un "no se hizo" trae al menos un aviso | `Reporte.Bien`, que Grafo prueba para todas sus operaciones (GRA-34). No necesita ninguna clase ni política: no clasifica |
| Puertos | identidades: nueva; reloj: ahora. Y, sin atar todavía, motor: guardar y motor: leer | PUE-27 (ninguna identidad se entrega dos veces) y PUE-26 (cada instante es mayor que los anteriores). Con eso, lo que GRA-2 pide como "alguna identidad libre y algún instante libre" lo dan los puertos (GRA-37, GRA-38). Lo del motor de base de datos (guardar) sigue sin atar: ver "Abierto" |
| Quien llama a anotar | la carga | nada. Grafo guarda lo que le pasan y no lo comprueba. Quien anota lo que ve un sensor es Anclaje (ANC-1, ANC-20) |
| Quien llama a rehacer lo calculado | un cálculo que no mira lo calculado, habla de cosas que existen y firma como cálculo | no está dicho de qué módulo son los cálculos |

## Invariantes

En `En Lean:` los archivos `Pasos.lean`, `Equivalencia.lean`, `P1_Relaciones.lean`,
`P3_Identidad.lean`, `P6_Autoria.lean` y `P7_NadaSeBorra.lean` son del spec general y están en
`docs/spec/lean/SldbSpec/`. Dicen algo del modelo. Una implementación lo hereda por GRA-2.

### De cada operación

- **GRA-1.** Para todo store recién creado, ver entrega un grafo sin nada: ni nodos, ni relaciones, ni hechos, ni clases, ni tipos de relación.
  - Cómo se comprobaría: **por propiedad**. Se crea un store y se mira.
  - En Lean: ley `ModuloGrafo.Cumple.nace_vacio`, `Grafo.lean`.
- **GRA-2.** Para todo estado y toda operación, aplicar la operación y después ver entrega el mismo contenido que ver y después aplicar la operación en el modelo con alguna identidad libre y algún instante libre. Y la identidad que la operación dice haber creado es esa, y el reporte que entrega es el del modelo. (Antes decía solo lo de la identidad creada; se agregó el reporte porque toda operación entrega uno.)
  - Cómo se comprobaría: **por comparación**. Después de cada operación se toman la identidad y el instante que el motor usó, se aplica la operación en el modelo con esos dos y se comparan nodos, relaciones y hechos como conjuntos, la identidad creada y el reporte.
  - En Lean: ley `ModuloGrafo.Cumple.fiel`, `Grafo.lean` (el reporte del modelo es `Grafo.reporte`, `Pasos.lean`); la equivalencia es `Grafo.Equiv`, `Equivalencia.lean`. No está probado que la corrida entera desde un store nuevo sea equivalente, salvo renombrar, a la del modelo con sus contadores (ver "Abierto").
- **GRA-3.** Para toda operación de las seis primeras que no cumple su condición, el grafo queda exactamente igual: mismos nodos, relaciones y hechos, misma identidad libre y mismo reloj.
  - Cómo se comprobaría: **por propiedad**. Se generan operaciones que no cumplen su condición y se compara lo que se ve antes y después.
  - En Lean: teorema `sin_delta_no_cambia`, `Pasos.lean`.
- **GRA-4.** Para todo autor que es un cálculo, crear un nodo, relacionar, retirar, aceptar, decir sin que sea propuesta y anotar sin que sea observación dejan el grafo exactamente igual.
  - Cómo se comprobaría: **por propiedad**. Se intenta cada una con un cálculo de autor. Sale de GRA-3.
  - En Lean: teorema `calculo_no_declara`, `P6_Autoria.lean`, para decir. Para las demás, la condición está en `OpSuma.delta`, `Operaciones.lean`, y no hay un teorema por cada una.
- **GRA-5.** Para toda relación cuyo tipo, origen o destino no es un nodo que existe, relacionar deja el grafo exactamente igual.
  - Cómo se comprobaría: **por propiedad**. Se relaciona con identidades que no existen. Sale de GRA-3.
  - En Lean: ley `OpSuma.delta` (la definición de la operación en el modelo), `Operaciones.lean`. No hay un teorema solo para este caso.
- **GRA-6.** Para todo sujeto que no existe, decir, anotar y retirar dejan el grafo exactamente igual.
  - Cómo se comprobaría: **por propiedad**. Sale de GRA-3.
  - En Lean: ley `OpSuma.delta` (la definición de la operación en el modelo), `Operaciones.lean`. No hay un teorema solo para este caso.
- **GRA-7.** Pasó a ANC-18.
- **GRA-8.** Pasó a ANC-19.
- **GRA-9.** Para todo hecho que no es una propuesta del grafo, aceptar y descartar dejan el grafo exactamente igual.
  - Cómo se comprobaría: **por propiedad**. Se intenta aceptar y descartar un hecho declarado, y uno que no está.
  - En Lean: teorema `aceptar_solo_propuestas`, `P6_Autoria.lean`, para aceptar. Para descartar, la condición está en `Grafo.paso`, `Operaciones.lean`, sin teorema.
- **GRA-10.** Pasó a ACC-12.
- **GRA-11.** Después de crear un nodo con un autor que no es un cálculo, hay un nodo más, queda dicho quién lo creó, y la operación entrega la identidad de ese nodo.
  - Cómo se comprobaría: **por propiedad**. Se crea y se mira.
  - En Lean: teorema `crearNodo_crea`, `P3_Identidad.lean`.
- **GRA-12.** Pasó a ANC-20.
- **GRA-13.** Pasó a ANC-21.
- **GRA-14.** Pasó a ANC-22.
- **GRA-15.** Después de retirar un sujeto que existe, ningún hecho salió, hay un hecho declarado que dice "retirado" y el sujeto se ve retirado.
  - Cómo se comprobaría: **por propiedad**.
  - En Lean: teorema `retirar_se_ve`, `P7_NadaSeBorra.lean`.
- **GRA-16.** Después de aceptar una propuesta, la propuesta sigue en el grafo y hay un hecho declarado más, firmado por quien aceptó.
  - Cómo se comprobaría: **por propiedad**.
  - En Lean: teorema `aceptar_no_reescribe`, `P6_Autoria.lean`.
- **GRA-17.** Pasó a ACC-13.
- **GRA-18.** Después de limpiar lo calculado, y después de rehacerlo, lo observado, lo declarado y lo propuesto son los mismos, y también los nodos y las relaciones.
  - Cómo se comprobaría: **por propiedad**. Se compara todo lo que no es calculado antes y después.
  - En Lean: teoremas `limpiar_conserva`, `recalcular_conserva` y `recalcular_conserva_resto`, `P7_NadaSeBorra.lean`.
- **GRA-19.** Para todo cálculo, limpiar lo calculado y rehacerlo da los mismos hechos que rehacerlo directamente, y rehacer dos veces da lo mismo que una.
  - Cómo se comprobaría: **por propiedad**. Se rehace, se limpia, se rehace y se comparan los hechos.
  - En Lean: teoremas `limpiar_y_recalcular` y `recalcular_idempotente`, `P7_NadaSeBorra.lean`.
- **GRA-34.** Para todo estado y toda operación, la operación entrega un reporte de una de tres maneras (se hizo, no hacía falta, no se hizo), y todo "no se hizo" trae al menos un aviso que dice qué pasó.
  - Cómo se comprobaría: **por propiedad**. Se generan operaciones que cumplen su condición y operaciones que no, y se revisa el reporte de cada una.
  - En Lean: teorema `ModuloGrafo.reporta_bien`, `Grafo.lean`. Sobre el modelo: `Grafo.reporte_bien`, `Pasos.lean`.
- **GRA-35.** Para toda operación que reporta "no se hizo" o "no hacía falta", lo que se ve después es el mismo contenido que antes: mismos nodos, relaciones y hechos.
  - Cómo se comprobaría: **por propiedad**. Se compara lo que se ve antes y después de las operaciones que reportan una de esas dos maneras. Sale de GRA-2.
  - En Lean: teorema `ModuloGrafo.callado_no_cambia`, `Grafo.lean`. Sobre el modelo: `noSeHizo_no_cambia` y `noHaciaFalta_no_cambia`, `Pasos.lean`.
- **GRA-36.** Rehacer lo calculado reporta siempre "se hizo"; limpiar lo calculado reporta "no hacía falta" si y solo si el grafo no tenía hechos calculados.
  - Cómo se comprobaría: **por comparación**. Se corre la misma operación en el modelo y en el motor y se compara el reporte.
  - En Lean: ley `ModuloGrafo.Cumple.fiel`, `Grafo.lean`, con la definición del reporte del modelo, `Grafo.reporte`, `Pasos.lean`. No hay un teorema solo para este caso.
- **GRA-37.** Para toda implementación atada a un puerto de identidades y a un puerto de reloj que cumplen su contrato, la identidad y el instante de cada operación son los que esos puertos entregan, toda identidad que se ve la entregó el puerto de identidades, y todo hecho que no es calculado tiene un instante que el reloj ya dejó atrás. Con eso, la implementación cumple GRA-2.
  - Cómo se comprobaría: **por comparación**. Se corre la misma secuencia en el motor y en el modelo, tomando del puerto la identidad y el instante de cada operación, y se compara. Se revisa también que las identidades que se ven estén entre las que el puerto dice haber entregado.
  - En Lean: ley `ModuloGrafo.ConPuertos.fiel`, `usadas` y `anteriores`; teorema `ModuloGrafo.ConPuertos.cumple`, `Grafo.lean`. Los contratos de los puertos son PUE-26 y PUE-27. El modelo con sus contadores es el caso de los puertos de referencia: `ModuloGrafo.referenciaConPuertos` y `referenciaConPuertos_cumple`. Auxiliares: `creado_es_siguiente` y `paso_reloj`.
- **GRA-38.** Para toda operación de una implementación atada a los puertos que hace un nodo nuevo, ese nodo lleva la identidad que el puerto de identidades entregó para esa operación, y el puerto no la había entregado antes.
  - Cómo se comprobaría: **por propiedad**. Todo nodo nuevo lleva una identidad que no estaba entre las usadas por el puerto. Sale de GRA-27 y GRA-37.
  - En Lean: teorema `ModuloGrafo.ConPuertos.nodo_nuevo`, `Grafo.lean`.
- **GRA-31.** Después de anotar una carga sobre un sujeto que existe, hay un hecho más, observado o declarado según se pidió, que lleva esa carga sin ningún cambio; los nodos y las relaciones son los mismos.
  - Cómo se comprobaría: **por propiedad**. Se generan cargas, se anotan, se mira el grafo y se compara la carga que salió con la que entró.
  - En Lean: teorema `anotar_deja`, `P3_Identidad.lean`.

### Para cualquier secuencia de operaciones

- **GRA-20.** Para toda secuencia de operaciones desde un store nuevo, lo que se ve tiene la estructura bien: las relaciones unen nodos que existen, todo hecho habla de algo que existe, y una identidad nombra una sola relación.
  - Cómo se comprobaría: **por propiedad**. Se generan secuencias y se revisa lo que se ve. Un test ve secuencias finitas, no todas.
  - En Lean: teorema `ModuloGrafo.alcanzable_estructura`, `Grafo.lean`. Sobre el modelo, con sus contadores: `pasos_bien`, `Pasos.lean`.
- **GRA-21.** Para toda secuencia de operaciones desde un store nuevo, ningún hecho declarado está firmado por un cálculo.
  - Cómo se comprobaría: **por propiedad**. Se generan secuencias, con cálculos de autor entre medio.
  - En Lean: teorema `ModuloGrafo.alcanzable_autoria`, `Grafo.lean`.
- **GRA-22.** Para toda secuencia de operaciones desde un store nuevo, toda relación tiene un hecho declarado que dice quién la declaró.
  - Cómo se comprobaría: **por propiedad**.
  - En Lean: teorema `ModuloGrafo.alcanzable_relsDeclaradas`, `Grafo.lean`.
- **GRA-23.** Para toda secuencia de operaciones desde un store nuevo, no hay dos nodos con la misma identidad.
  - Cómo se comprobaría: **por propiedad**.
  - En Lean: teorema `desde_vacio_unicos`, `P3_Identidad.lean`, sobre el modelo. Para un motor sale de GRA-27: todo nodo nuevo lleva una identidad que no estaba usada.
- **GRA-24.** Una relación solo aparece con relacionar. (La otra mitad, "un ancla solo aparece con anclar o con anclar de nuevo", pasó a ANC-23.)
  - Cómo se comprobaría: **por propiedad**. Después de cada operación de otra clase se cuentan las relaciones.
  - En Lean: teorema `relacion_solo_por_relacionar`, `P1_Relaciones.lean`.

### Salvo renombrar

- **GRA-32.** Para todo par de grafos que son el mismo salvo renombrar, si uno tiene la estructura bien, la autoría bien y toda relación declarada, el otro también; lo que está retirado en uno lo está en el otro; y si de un grafo a otro no se perdió ningún hecho observado o declarado, entre sus equivalentes tampoco.
  - Cómo se comprobaría: **por propiedad**. Se genera un grafo, se renombran sus identidades, se cambia su reloj por otro que conserva el orden, se desordenan sus listas y se revisan las mismas propiedades en los dos.
  - En Lean: teoremas `Grafo.Equiv.estructura`, `Grafo.Equiv.autoria`, `Grafo.Equiv.relsDeclaradas`, `Grafo.Equiv.retirado`, `Grafo.Equiv.firmes` y `Grafo.Equiv.calculo`, `Equivalencia.lean`.
- **GRA-33.** Hay dos grafos con el mismo contenido tales que uno está bien formado y el otro no, y dos tales que uno tiene sus nodos sin repetir y el otro no.
  - Cómo se comprobaría: **por propiedad**. Son dos ejemplos fijos: mover el contador de identidades, y repetir un nodo en la lista.
  - En Lean: teoremas `bien_no_se_conserva` y `sin_repetidos_no_se_conserva`, `Equivalencia.lean`.

### Lo que el módulo no hace nunca

- **GRA-25.** Ninguna operación quita un nodo.
  - Cómo se comprobaría: **por propiedad**. Después de cada operación, todo nodo de antes sigue. Que valga para todas las secuencias no se puede con un test.
  - En Lean: teorema `ModuloGrafo.no_quita_nodos`, `Grafo.lean`.
- **GRA-26.** Ninguna operación quita un hecho observado o declarado.
  - Cómo se comprobaría: **por propiedad**. Después de cada operación, también descartar, limpiar y rehacer, todo hecho observado o declarado de antes sigue.
  - En Lean: teorema `ModuloGrafo.no_quita_firmes`, `Grafo.lean`.
- **GRA-27.** Ninguna operación reutiliza una identidad, y ninguna crea más de un nodo: todo nodo que aparece con una operación lleva la identidad que la operación entrega, y esa identidad no era de ningún nodo ni de ninguna relación.
  - Cómo se comprobaría: **por propiedad**. Todo nodo nuevo lleva una identidad que no estaba.
  - En Lean: teorema `ModuloGrafo.nodo_nuevo_no_usado`, `Grafo.lean`. Sobre el modelo: `identidad_no_se_reutiliza`, `paso_nodo_nuevo` y `paso_a_lo_mas_un_nodo`, `P3_Identidad.lean`.
- **GRA-28.** Pasó a ANC-24.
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
- La que no hace una operación y no avisa: GRA-34. La que dice "no se hizo" o "no hacía falta" y
  cambia algo: GRA-35. La que dice "no hacía falta" cuando había algo calculado, o "se hizo"
  cuando no cumplía la condición: GRA-2, GRA-36.
- La que deja una relación hacia un nodo que no existe: GRA-5, GRA-20.
- La que deja que un cálculo declare: GRA-4, GRA-21.
- La que borra un nodo o un hecho declarado al retirar: GRA-15, GRA-25, GRA-26. Está
  demostrado que la que pierde un hecho observado o declarado no cumple.
- La que al aceptar reescribe la propuesta: GRA-16.
- La que reutiliza una identidad: GRA-23, GRA-27, GRA-38. Con los puertos, la que usa una identidad que el puerto no entregó: GRA-37. Está demostrado que la que le da a un nodo
  la identidad de una relación que ya estaba no cumple.
- La que cambia una carga al guardarla: GRA-31.
- La que pone a un hecho un instante que el reloj no dejó atrás, o a una operación una identidad o un instante distintos de los que entregaron los puertos: GRA-37.

Dos que el concilio mostró y siguen cumpliendo: la que guarda un estado de falla que ver no
muestra, y la que solo acumula la lista de operaciones. El contrato habla de lo que se ve, no
de que algo quede guardado en el motor de base de datos. Eso sigue sin atar a Puertos (ver "Abierto").

## Decisiones pendientes

Los números son los de `docs/spec/lean/README.md`. Aquí van solo las que tocan una operación
o un invariante de este módulo.

- **4. ¿Un cálculo puede observar?** El spec eligió que sí: anotar una observación no pide que
  el autor no sea un cálculo. Afecta a GRA-4 y GRA-31.
- **7. ¿Retirar es definitivo?** El spec eligió que sí. Afecta a GRA-15 y GRA-26.
- **12. ¿El núcleo conoce "retirado" y "cambió afuera"?** Grafo conoce "existe" y "retirado".
  "Cambió afuera" ya no es de Grafo: es una carga de Anclaje. Afecta a GRA-15.
- **13. La limpieza que quita nodos sin apoyo.** El spec eligió no tenerla. Choca con GRA-25 y
  GRA-26.
- **17. Descartar una propuesta no tiene autor ni deja rastro, y aceptar la conserva.** Así
  está hoy: se puede aceptar dos veces. Afecta a GRA-9 y GRA-16.
- **18. ¿Un cálculo puede leer lo que otro calculó?** El spec eligió que no. Afecta a GRA-19.
- **19. Los hechos no tienen identidad.** Aceptar y descartar los nombran por su valor. Afecta
  a GRA-9 y GRA-16, y es una de las dos cosas que impiden probar la comparación de corridas
  enteras salvo renombrar (ver "Abierto").
- **20. ¿Sobre algo retirado se puede seguir relacionando, anotando o diciendo?** El spec
  eligió que sí: ninguna condición de Grafo mira si el sujeto está retirado. Afecta a GRA-5 y
  GRA-6.
- **21. ¿Aceptar y retirar los puede hacer un agente, o solo una persona?** El spec eligió los
  dos: la condición solo pide que no sea un cálculo. Afecta a GRA-4.
- **25. La forma de la equivalencia salvo renombrar.** Conjuntos y no listas; la fecha de lo
  calculado no se compara; una carga no se renombra por dentro. Fijado así en esta etapa; lo
  confirma JP. Afecta a GRA-2, GRA-32 y GRA-33.

Las decisiones 5, 6 y 16 (qué hace una regla) pasaron a Acción. Las 14 y 15 (la huella y el
cambio) pasaron a Anclaje.

## Abierto

- Stores: un nombre vale en su store, y relaciones entre stores.
- **Comparar corridas enteras.** GRA-2 compara un paso. Para comparar la corrida entera de un
  motor con la del modelo desde el vacío hace falta probar que el paso del modelo respeta la
  equivalencia. Faltan dos cosas en el spec: una ley que diga que un cálculo no depende de los
  números de las identidades ni del orden de las listas, y que aceptar y descartar no nombren
  un hecho por su valor (decisión 19). Es un hallazgo de esta etapa.
- **Atar la identidad y el instante a los puertos.** Resuelto: GRA-37 y GRA-38 (`ConPuertos`).
  Queda lo que los puertos no dicen: un puerto de identidades que arranca de cero al reabrir
  el store cumple PUE-27 en cada apertura (ver "Abierto" de `docs/spec/modulos/puertos.md`).
- **No hay un invariante por cada fila de la tabla.** Decir, descartar y relacionar no tienen
  un teorema que diga qué queda cuando sí se hacen. Lo cubre GRA-2.
- **Clasificar el aviso de una operación que no se hizo.** Grafo entrega el reporte con un
  aviso sin clase (GRA-34). Ponerle clase es de quien expone la operación, con Errores y
  hallazgos. Ningún invariante de aquí dice cómo se expone.
- **Guardar.** Ningún invariante dice que lo que se ve quedó guardado en el motor de base de
  datos. `ConPuertos` ata el reloj y las identidades, no motor: guardar ni motor: leer.
