# Abierto: abrir un store migra solo

Clase de página: abierto. Fecha: 2026-11-28. **Resuelto por JP el 2026-11-28**: ver el final.
De esto dependen 48 de las 125 entradas de deuda de anillos.

## Lo que pasa hoy

Leído en el código (`components/sldb/stores/open_store.py`, `components/sldb/store/migration.py`).

- Toda operación de la API empieza abriendo el store con `open_store`.
- Si el store existe, `open_store` llama siempre a `migrate_store_layout`.
- En un store al día, esa llamada solo lee: carga el índice, comprueba que todo está en su
  ruta canónica y vuelve. Es el caso común.
- En un store con layout viejo, mueve archivos de índice, reescribe los índices por modelo y
  los semánticos, y guarda el índice del store. Eso pasa también cuando la operación era de
  solo lectura.
- Hubo un comando explícito para migrar, stores migrate-layout, retirado el 2026-12-14. Y `deskops doctor`
  ya manda a correrlo cuando ve un layout viejo.
- Tres tests llaman a la migración directo; uno documenta que "abrir migra".

## Por qué importa

- **Para los anillos.** La migración es del anillo 2 (el store entero) y abrir lo usan 48
  archivos del centro. Mientras abrir migre, abrir no puede bajar al centro.
- **Para los principios.** "Preguntar no cambia nada" (principio 8) y "explicitar todo": hoy una
  consulta puede reescribir índices sin que nadie lo pida.

## Opciones

| | Qué cambia | Costo |
|---|---|---|
| **A. Dejarlo** | Nada. | Las 48 entradas quedan para siempre; abrir sigue siendo del anillo 2. |
| **B. Abrir detecta, migrar se pide** | Abrir comprueba si el layout es viejo (lectura pura) y, si lo es, falla con un mensaje que dice qué comando correr. Migrar queda solo en stores migrate-layout (retirado el 2026-12-14). | Un store viejo deja de funcionar hasta que alguien lo migre. Es un cambio visible para quien tenga stores antiguos. |
| **C. Dos formas de abrir** | Una del centro que no migra, y otra del anillo 2 que migra y después abre, usada por las caras. | Hay que decidir en cada uno de los 48 lugares cuál se llama. Es el más invasivo. |

## Recomendación del agente

B. Es lo coherente con los principios, el comando explícito ya existe, y el mensaje de error
sigue un patrón que el repo ya usa para los índices sin fusionar ("corre tal comando"). Va con
aviso en el registro de cambios, porque cambia lo que le pasa a un store viejo.

Lo que no sé: cuántos stores con layout viejo quedan en uso. En el workspace, `marcado` tenía
shards bajo el layout anterior.

## Segundo freno, encontrado el 2026-11-28

La migración no es lo único que impide bajar `open_store` al centro. Hay una segunda cadena:

- `open_store` usa `api/stores/store_discovery.py` para encontrar el store;
- ese archivo usa `resolve_link` de `store/link_path.py` para seguir un enlace a otro store;
- y `resolve_link`, cuando en la ruta anotada no hay un store, busca el nombre en el catálogo de
  la máquina (`store/catalog.py`), que es del anillo 2. Lo hace con un import escondido dentro de
  la función.

Así que para bajar las 48 entradas hacen falta las dos decisiones:

1. Si abrir migra solo o migrar se pide (las opciones de arriba).
2. Si encontrar un store puede consultar el catálogo de la máquina. Un store enlazado que no
   está en su ruta se busca hoy por nombre en un registro global. O eso es parte de abrir, y
   entonces el catálogo baja al centro; o es un paso aparte de "varios stores", y abrir solo
   conoce rutas.

Elegir B en la primera sin resolver la segunda no baja ninguna entrada de deuda. Sí cambia el
comportamiento: una consulta deja de reescribir índices.

## Resuelto (JP, 2026-11-28)

Las dos preguntas dejan de tener sentido con dos cosas que JP fijó:

1. **Los stores se registran en un registro central.** Desde cualquier store se llega a otro a
   través de ese registro, además de por enlace directo. Las direcciones globales (`gst`, `gse`:
   una `g` antes de la estructural o de la semántica) llegan siempre. Hoy no es así, y es lo que
   falta. Un store no es un esquema de base de datos: se parece a un espacio de nombres de
   código. Ver [`../mecanismos/stores-y-registro.md`](../mecanismos/stores-y-registro.md).
2. **Migrar es tarea aparte**: un servicio que lo automatice.

Consecuencia: consultar el registro central es parte de encontrar un store, así que el catálogo
baja al centro junto con abrir. La migración sale de abrir cuando exista ese servicio; hasta
entonces se queda donde está.
