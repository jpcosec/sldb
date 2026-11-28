# Mecanismo: stores y registro central

Clase de página: mecanismo. Fecha: 2026-11-28. Lo fijó JP ese día; la redacción es del agente.

## Cómo tiene que ser

- Un store es el contexto dentro del cual valen los nombres. No es un esquema de base de datos:
  se parece a un espacio de nombres o a una clase de código.
- Todos los stores se registran en un registro central.
- Desde cualquier store se llega a otro de dos formas: por un enlace directo, o a través del
  registro central.
- Hay direcciones globales, que llegan siempre: la estructural y la semántica con una `g`
  adelante (`gst`, `gse`). Resuelven por el registro, sin depender de dónde esté parado quien
  pregunta.
- Encontrar un store, incluido buscarlo en el registro, es parte del centro del sistema: sin eso
  no se puede abrir nada.

De qué principio cuelga: el 1 (un nombre vale en su contexto, y que dos cosas de contextos
distintos son la misma se declara).

## Lo que falta

- El registro central como pieza de primera clase. Lo que hay es un catálogo de la máquina que se
  consulta solo cuando un enlace directo no encuentra su store.
- Las direcciones globales en todas las entradas. Existen solo en una rama vieja de la línea de
  comandos.
- Que el registro y la resolución de direcciones estén en el centro. Hoy el catálogo está en el
  anillo 2 y abrir un store lo alcanza por un import escondido.

## Migraciones

Pasar un store de un layout viejo al vigente es tarea aparte: un servicio que lo automatice.
No es parte de abrir. Mientras ese servicio no exista, abrir sigue migrando como hoy.
