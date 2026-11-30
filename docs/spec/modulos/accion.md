# Módulo Acción

Estado: borrador, sin aprobar. Fecha: 2026-11-30. Es el spec del módulo, no del código de hoy.
Su contrato en Lean está en `docs/spec/lean/SldbSpec/Modulos/Accion.lean`.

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

## De quién depende

- De Consulta: la condición de una regla es una consulta guardada en su nodo, y la evalúa
  Consulta.
- De Sostén, por una razón: una condición puede preguntar por el estado de un nodo ("si quedó
  suelto, proponer que se revise").
- De Grafo, por medio de ellos: lo que deja es una operación del grafo (`actuar`).

## Qué entrega

| Operación | Entrada | Efecto |
|---|---|---|
| ejecutar una regla | el nodo de la regla | una propuesta por cada cosa que su condición halla, firmada por quien creó la regla |

### Qué lleva una regla

Una regla es un nodo que lleva una consulta guardada, como cualquier eje
(`docs/spec/modulos/consulta.md`). De lo guardado salen dos cosas: la condición, que es una
consulta que entrega sobre qué actuar, y lo que la regla propone sobre cada caso.

Una regla no hace nada si su nodo no lleva una consulta, si está retirada, si nadie la creó, o
si su condición no halla nada o no se pudo mirar.

## Qué garantiza

Demostrado sobre el modelo y el contrato:

- Ejecutar una regla no toca nodos, relaciones ni anclas, y no quita ningún hecho.
- Todo hecho que aparece es una propuesta, firmada por quien creó la regla, con el texto que
  la regla lleva, y sobre algo que su condición halla.
- Una regla retirada no hace nada.
- Si la condición no halla nada, no pasa nada.
- La regla sí actúa: en un estado listo, sobre cada cosa que su condición halla y que existe,
  queda una propuesta nueva.
- Preguntar no dispara nada: después de cualquier pregunta a Consulta o a Sostén no hay un
  solo hecho más.

## El contrato

Un motor tiene su propio estado. Cumple si:

1. Ejecutar un nodo que no lleva una regla deja todo como se veía.
2. Ejecutar una regla da lo mismo que, en el modelo, actuar con el texto de la regla sobre una
   lista de sujetos. Todos esos sujetos los halla la condición. Y cuando Consulta está lista,
   son todos los que la condición halla.

Así se prueba un motor: se arma el mismo grafo en el modelo y en el motor, con una regla
guardada; se prepara; se ejecuta la regla en los dos lados; y se comparan las propuestas.

Lo que cada ley descarta:

| Ley | Motor tramposo que descarta |
|---|---|
| sin regla no hace nada | el que actúa con una regla que no está en el grafo |
| el texto es el de la regla | el que dice algo que le pasaron por fuera |
| los sujetos los halla la condición | el que actúa sin mirar la condición |
| en un estado listo, sobre todos | el que nunca hace nada |
| lo que deja es `actuar` del modelo | el que declara, o firma con otro autor |

## Abierto

- **Corregir.** Una regla solo propone. Entonces, sin una persona o un agente que acepte, el
  sistema no corrige nada declarado. `docs/spec/principios/criterios.md` rechaza "un sistema
  que solo avisa y nunca puede corregir". Si corregir exige declarar, hay que decir quién
  firma y dentro de qué alcance. Es de JP (decisión 5 de `docs/spec/lean/README.md`).
- **Qué hace de un nodo una regla** (decisión 16). Aquí, que lleve una consulta guardada como
  texto. El principio 4 pide más: que la regla esté en la red como nodos y relaciones.
- **Sobre qué actúa una regla.** Aquí, sobre cada cosa que su condición halla. La otra opción
  es un sujeto fijo escrito en la regla. El spec no lo dice.
- **Qué regla produjo un hecho.** La propuesta la firma quien creó la regla, pero no dice cuál
  regla fue: un hecho no tiene dónde decirlo. Sin eso no se puede decir que una acción "se
  sostiene o cae como los demás" cuando su regla cae. Depende de si el apoyo es del hecho
  (decisión 1).
- **Una regla en duda sigue actuando.** Solo una regla retirada se detiene. La duda no es
  falsedad. Sin decidir.
- **Quién firma lo calculado.** Lo que una regla deja es una propuesta de quien la creó. Lo
  calculado lo produce un cálculo y lo firma un cálculo (decisión 6).
- **Qué dispara una acción.** Aquí solo existe "ejecutar ahora". Faltan los disparadores: se
  detectó un cambio, alguien pidió escribir, un nodo cambió de estado.
- **Antes y después, y rechazar una escritura.** Rechazar ya es una operación del modelo; falta
  unirla con una regla guardada (decisión 22).
- **Las compuertas**: qué puede tocar una regla, y que no pueda más que quien la creó.
- **Lo ejecutable.** Correr algo por Puertos y anclar su resultado.
- **Si la condición miró solo una parte.** Aquí la regla actúa sobre lo que halló.
- **Repetir.** Ejecutar dos veces la misma regla deja dos propuestas iguales salvo por la
  fecha.
