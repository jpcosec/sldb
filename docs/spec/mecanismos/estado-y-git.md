# Mecanismo: el estado del store y git

Clase de página: mecanismo. Fecha: 2026-11-28. La regla es de JP; el diagnóstico y la propuesta
son del agente, sin revisar.

## La regla

1. **Todo se versiona en git, salvo la caché.** Caché es: huellas, embeddings y cualquier
   artefacto que se puede rehacer; representaciones o consultas derivadas que se guardan para no
   recalcular; y cambios de una interfaz que todavía no se guardaron.
2. **El estado de un archivo es información, no un freno.** Que un archivo esté modificado, sin
   versionar o sin declarar es un hecho que sldb registra. Nunca debe impedir un merge ni un test.
3. **Hay que separar lo esperable del error.** Y un error de verdad tiene que poder arreglarse
   solo, una vez, sin volverse un problema recurrente.

De qué principio cuelga: el 7 (lo calculado no vale por sí mismo y se rehace) y el 8 (una
respuesta distingue "no hay" de "no se miró", y preguntar no cambia nada).

## Lo que hoy contradice la regla

| Qué pasa hoy | Por qué contradice | Qué debería pasar |
|---|---|---|
| Los índices derivados (`store_index.yaml`, un índice por modelo) llevan huellas y cuentas, y están versionados en `.sldb/core/`. | Son caché, y están en git. Dos ramas que tocan documentos distintos chocan en ellos. Por eso existe un driver de merge y un comando para rehacerlos. | Fuera de git. Se rehacen al abrir. El driver de merge deja de hacer falta. |
| Un checkout queda "sucio" con decenas de registros modificados después de correr cualquier comando. | Lo que cambia es caché. Nadie sabe si puede commitear o no, y una sesión no se atreve a tocar lo de otra. | Correr un comando no ensucia el árbol de git. |
| `sldb stores build` sale con error por un archivo sin declarar. | Es un hecho esperable (alguien creó un archivo), reportado como error. Tumbó el CI de sldb tres días por un archivo de otro repo. | Es un aviso. Queda registrado y el build sigue. |
| Un store enlazado que no está se reporta como aviso y el build sigue. | Este sí está bien. | Igual. |
| La puerta de afirmaciones fallaba por documentos históricos. | Leía como afirmación sobre hoy algo que registra el pasado. | Ya corregido: documentos y carpetas de evidencia se tratan aparte. |

## Propuesta

**Clasificar cada estado en una de tres clases**, y escribirlo donde se declara la política del
store:

- **Hecho**: se registra y no detiene nada. Archivo sin declarar, archivo modificado, índice
  ausente, store enlazado que no está.
- **Reparable**: sldb lo arregla solo la primera vez que lo ve, y deja dicho que lo hizo. Índice
  derivado atrasado o corrupto, layout viejo, marcadores de merge en un archivo de caché.
- **Error**: detiene la operación que lo encontró, y solo esa. Un documento que no se puede leer,
  una declaración que se contradice, un conflicto real en el mismo documento.

**Sacar la caché de git.** Mover fuera de `.sldb/core/` todo lo que lleve huellas o cuentas. Lo
que queda versionado es lo declarado y lo observado.

**Que ningún comando de lectura ensucie el árbol.**

## Cómo se comprueba

- Después de `sldb stores build` y de la suite, `git status` no muestra cambios.
- Dos ramas que tocan documentos distintos se fusionan sin conflicto y sin driver.
- El build de un store con un archivo sin declarar sale con 0 y lo dice.
