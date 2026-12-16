# Cierre del refactor a módulos

Clase de página: medición y estado. Fecha: 2026-11-30. Medido sobre `main` en `0d161f13b`.

El refactor quedó cerrado en lo que se decidió hacer en Python. Lo que no se hizo está listado
abajo, con su razón.

## Qué quedó

| | Antes (2026-11-27) | Ahora |
|---|---|---|
| Contrato | 33 ejes por tecnología, 6 anillos | 27 ejes, uno por módulo de [`modulos.md`](modulos.md), en 8 anillos (`k0` a `k5`, `lib`, `faces`) |
| Archivos de src/sldb (layout anterior a Polylith) | 1.252 | 1.210 |
| Imports hacia un anillo externo | 138 (con la vara vieja) | 70 (con la vara nueva, más estricta) |
| Funciones sobre el techo de tamaño | 3 | 0 |
| Llamadas a git fuera del puerto | 14 | 0 |
| Archivos ubicados sin certeza | 438 | 0 |
| Imports de piezas internas de la CLI de sldb desde producción de un consumidor | 16 | 0 |

Reparto del código: 246 archivos en el kernel, 719 en librerías y 45 en la cara MCP.

Puertas que corren en `bash tools/check.sh --fast`, todas en verde:

- núcleo aislado, capas, identidad;
- ejes: cada archivo en un solo eje;
- anillos: nadie importa hacia afuera, salvo la deuda escrita;
- tamaño;
- puertos: solo `components/sldb/ports/git.py` corre git;
- librerías: una librería importa a otra solo si lo declara (98 pares, 391 imports);
- superficie: lo que piden deskops, specIR y graph_ui está declarado.

## Cómo se hizo

| Paso | Dónde |
|---|---|
| Anillos y deuda escrita | PR #5 |
| Taxonomía de comandos | PR #6 |
| Puerto de git, puerta de puertos, archivo en un solo eje | PR #7 |
| Puerta de afirmaciones en verde | PR #8 |
| El contrato habla de módulos; anillos del kernel | PR #10 |
| CI en pausa; sale la reconstrucción del store del proyecto | PR #11 |
| Test de uso completo de la CLI | PR #12 |
| Reparto revisado y puerta entre librerías | PR #13 |
| Borrar y unificar, tres firmas largas | `952054938` |
| Lo que usan los consumidores sale por `sldb.api`; las caras llaman a la API | `078ea9bee`, `cd18133c2` |
| deskops y graph_ui repuntados | `fa26a693b` (deskops), `ec47ca0` (graph_ui) |
| Fuera los puentes de la CLI | `0d161f13b` |

La lista de qué se borró y por qué está en [`borrar-y-unificar.md`](borrar-y-unificar.md).

## Lo que no se hizo, y por qué

- **Cortar los 70 imports que quedan del kernel hacia librerías.** 63 salen del kernel hacia una
  librería y 7 van dentro del kernel hacia un nivel más alto. El par más pesado es Grafo hacia
  los modelos de documento. Cortarlo es que el kernel lea una fuente sin modelo, y eso es lo
  que el modelo semántico del grafo viene a resolver ([`modelo-semantico.md`](modelo-semantico.md)).
  kimun ya lo tiene resuelto por diseño. Hacerlo en Python sería trabajo doble si kimun pasa a
  ser el núcleo.
- **Mover los archivos a carpetas por módulo.** Un módulo sigue siendo una lista de rutas sobre
  `api/`, `store/`, `core/` y `runtime/`. Moverlos rompe a los consumidores una vez ahora y otra
  al migrar.
- **Desatar el nudo de las librerías.** Las 17 se importan entre sí; 32 pares van en los dos
  sentidos. Quedó declarado tal como está, y la puerta impide que crezca.
- **Los duplicados que marca la taxonomía de comandos.** Esperan al rediseño de comandos
  ([`metodologia-rediseno-de-comandos.md`](metodologia-rediseno-de-comandos.md)).
- **Reescribir los tests.** Hay 255 archivos de test. Existe ya el test de uso completo de la
  CLI (`test/bases/sldb/cli/test_cli_full_use.py`), escrito contra operaciones. Los tests de contrato entre
  módulos y el borrado de los viejos van después del rediseño de comandos, cuando las fronteras
  no se muevan más.

## Lo que quedó a la vista

- **Los consumidores importan módulos internos de sldb.** Ya no de la CLI, pero sí del resto:
  deskops usa `sldb.runtime.validation` en 12 archivos, `sldb.store.io` en 4 y
  `sldb.store.layout` en varios; graph_ui usa `sldb.store.io` y `sldb.runtime.validation`. La
  puerta de superficie cuenta 60 símbolos pedidos sin una puerta que los declare. La cifra del
  contrato (21) es vieja: se midió con un solo consumidor a la vista.
- **`hum-scrapper` y `ontology`** figuran como consumidores y no están en esta máquina. Lo último
  medido de ellos, antes de este trabajo: ningún import de la CLI.
- **El caché sigue versionado.** Dos veces en este trabajo un índice derivado con hashes frenó
  algo: el CI y un `git pull`. Sacarlo de git depende del motor
  ([`estado-y-git.md`](estado-y-git.md)).
- **5.142 documentos en el store del proyecto**, de los que cerca del 90 % los generó una
  máquina. Deberían ser nodos, no documentos.
- **La reconstrucción del store tarda cerca de un segundo por documento.** Cada escritura rearma
  el grafo de reglas entero.
- **La mayoría de los 438 archivos se revisó por su cabecera**, no completos.

## Lo que sigue, en el orden de JP

1. Modelo semántico del grafo: decidir los tres puntos abiertos de
   [`modelo-semantico-comparacion.md`](modelo-semantico-comparacion.md).
2. Rediseño de comandos, con su metodología.
3. Documento de diferencias con el estado actual, al desk, y la evaluación de kimun.
