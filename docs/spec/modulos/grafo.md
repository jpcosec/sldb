# Módulo Grafo

Estado: borrador, sin aprobar. Fecha: 2026-11-30. Es el spec del módulo, no del código de hoy.
Su contrato en Lean está en `docs/spec/lean/SldbSpec/Modulos/Grafo.lean`.

## Qué hace

Guarda nodos, relaciones y hechos dentro de un store, con su identidad, su autor y cómo se
supo cada cosa. Es solo significado.

## Qué no hace

- No conoce fuentes, archivos ni árboles. Un ancla, para él, es un dato que guarda.
- No pone nombres: no trae clases, ejes ni tipos de relación.
- No decide si algo es cierto, ni qué se sigue de un cambio.
- No habla con el disco ni con git: lo hace por Puertos.

## De quién depende

Solo de Puertos (guardar y leer, la identidad nueva, el reloj).

## Qué entrega

Una sola forma de cambiar el grafo: aplicar una operación del conjunto cerrado.

| Operación | Entrada | Efecto |
|---|---|---|
| crear un nodo | autor | un nodo nuevo y el hecho de quién lo creó |
| anclar | autor, dónde, contenido, huella, regla | un nodo, su ancla y lo que se vio |
| relacionar | autor, tipo, origen, destino | una relación y el hecho de quién la declaró |
| decir | autor, sujeto, si es propuesta, texto | un hecho declarado o propuesto |
| retirar | autor, sujeto | un hecho declarado que dice "retirado" |
| notar un cambio | autor, nodo, huella nueva o "desapareció" | un hecho observado, si de verdad cambió |
| anclar de nuevo | autor, nodo, dónde, contenido, huella, regla, motivo | un ancla más y el hecho de quién y por qué |
| aceptar | autor, propuesta | un hecho declarado; la propuesta queda |
| actuar | regla, efecto, sujeto, texto | un hecho firmado por quien creó la regla |
| descartar | propuesta | la propuesta sale |
| limpiar lo calculado | | salen los hechos calculados |
| rehacer lo calculado | un cálculo | se derivan de nuevo |

Una operación que no cumple su condición no hace nada. Informarlo como hallazgo es de quien la
expone.

Y una forma de leerlo: como grafo del modelo. Preguntar es de Consulta.

## Qué garantiza

Todo esto está demostrado sobre el modelo, y lo hereda cualquier implementación que cumpla el
contrato:

- Un store nuevo no trae nada.
- Todo estado alcanzable es un grafo bien formado: las relaciones unen nodos que existen, las
  anclas atan nodos que existen, y todo hecho habla de algo que existe.
- Ninguna operación quita un nodo ni reutiliza una identidad.
- Ninguna operación quita un hecho observado o declarado.
- Ningún cálculo declara.
- Toda relación tiene quién la declaró.
- Borrar lo calculado y rehacerlo da lo mismo.

## El contrato

Una implementación tiene su propio estado. Dice cómo se lee ese estado como grafo del modelo y
cómo aplica una operación. Cumple si aplicar una operación y después mirar da lo mismo que
mirar y después aplicar la operación en el modelo.

Así se prueba una implementación: se corre la misma secuencia de operaciones en el modelo y en
el motor, y se compara lo que se ve.

## Abierto

- Las trece decisiones pendientes de `docs/spec/lean/README.md`.
- Stores: un nombre vale en su store, y relaciones entre stores.
- La limpieza que quita nodos sin apoyo.
- Qué pide a Puertos, con precisión: está en el spec de Puertos.
