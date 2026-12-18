# Abierto: qué es un hook

Clase de página: abierto. Fecha: 2026-11-27. Planteado por JP.

## La pregunta

No es "quién ejecuta cuando una afirmación se apoya en un resultado". JP (2026-11-27): la
pregunta es otra.

1. Qué son los hooks.
2. Con qué mecanismos funcionan.
3. Qué gates tienen.
4. Cómo se mete a una persona en el medio (HITL) sin hacerlos un cacho.

Dónde corre y cómo corre lo define cada hook; no es una decisión general.

## Dónde ya apareció la palabra

En cuatro lugares, sin una definición común:

| Dónde | Qué se dijo | Quién |
|---|---|---|
| Tipo de relación | En kimun las relaciones se tipan: herencia, transclusión, hook y las demás. | JP, 2026-11-26 |
| Ancla a un resultado | Un valor hasheado puede venir de ejecutar algo y anclar su resultado. Pedido hace tiempo y nunca cumplido. Diferido a después del refactor. | JP, 2026-11-27 |
| Automatización | La primera etapa es "hooks, y el árbol". Y: pre y post-hooks podrían evitar el daemon. | JP, 2026-11-26 |
| Máquina de estados | Es un tipo de documento más, con hooks y condicionales. Diferido a después del refactor. | JP, 2026-11-27 |

Aparte, fuera del core: un hook que bloquea escribir sobre rutas seguidas. JP lo difirió por
ser posterior al core.

## Lo que el whitepaper ya fija y un hook tiene que respetar

- Lo que sldb reconoce se declara como dato: un hook también.
- Una persona o un agente declaran, y queda quién fue: la parte de la persona en el medio es
  una declaración.
- Preguntar no cambia nada: un hook no corre por una consulta.
- Las mismas reglas por cualquier puerta.
- sldb no sabe de qué trata el proyecto: qué hace un hook es contenido de quien lo declara.

## Definición

Del agente, por encargo de JP (2026-11-28: no preguntar más por esto). Usa solo lo que los
niveles 1 y 2 ya dicen.

**Qué es.** Un hook es un nodo que lleva algo que se ejecuta. Como todo nodo, tiene autor, y
tiene relaciones hacia tres cosas:

- **qué lo dispara**: un hecho. Los que hay: se detectó un cambio en algo anclado; alguien pidió
  escribir; un nodo cambió de estado; o alguien lo pidió a mano;
- **su condición**: una consulta. Si no se cumple, no corre;
- **su efecto**: lo que puede hacer, que es una de cuatro cosas, de menor a mayor consecuencia:
  calcular algo; observar algo y anclar el resultado; proponer un cambio; o rechazar una
  escritura que se pidió.

Corre antes o después. Antes de una escritura puede rechazarla. Después de un hecho, reacciona.

**Con qué funciona.** El módulo Acción del kernel hace tres cosas y nada más: evalúa la
condición con Consulta, hace correr lo ejecutable por Puertos, y registra el resultado como un
hecho con su origen. Dónde corre y cómo corre lo dice cada hook.

**Qué lo frena.** Cuatro compuertas, todas dichas en el propio nodo:

1. la condición;
2. el autor: el hook actúa con la autoridad de quien lo declaró, no con más;
3. el alcance: qué puede tocar. Solo calcular; escribir adentro; o escribir afuera;
4. el origen de lo que produce: lo que un hook calcula es calculado, y lo que observa es
   observado. Nunca queda como declarado por una persona.

**La persona en el medio, sin estorbar.** Un hook no se detiene a pedir permiso. Cuando su
efecto tiene consecuencia (escribir afuera, o decir algo en nombre de alguien), no lo hace:
deja una propuesta. La persona entra igual que en todo lo demás, declarando o descartando. Los
hooks que solo calculan u observan corren solos. Así la persona aparece solo donde hay algo que
decidir, y el hook nunca queda esperando.

**Lo que resuelve.** Las cuatro apariciones de la palabra son el mismo mecanismo:

| Aparición | Cómo queda |
|---|---|
| Tipo de relación "hook" | La relación entre un nodo y el hook que lo vigila o lo sigue. |
| Ancla a un resultado ejecutado | Un hook de efecto "observar": corre algo y ancla su resultado con huella. |
| Primera etapa de la automatización | Hooks disparados por "se detectó un cambio" y por "alguien pidió escribir". |
| Máquina de estados | Estados y pasos como nodos y relaciones; cada paso lleva su condición y sus hooks. |

**Fuera de esta definición**: en qué lenguaje se escribe lo ejecutable, y cómo se aísla al
correr. Es del nivel 3.


## Declaración por modelo (2026-12-17)

Pedido de deskops, decidido por JP: declarar un tipo de documento declara sus hooks. Un modelo
declara `__hooks__ = [{name, on, when, run}]` (`components/sldb/store/edge_index/model_hooks.py`): `on` es el
hecho (`create`, `update`, `delete`, `move`), `when` la condición (un predicado del lenguaje de
reglas sobre el payload) y `run` el efecto, opaco para sldb. `sldb.api.hooks_due(store,
desde=cursor)` lee los eventos de escritura y devuelve los disparos; sldb no corre ninguno:
quien declara el hook decide dónde y cómo corre, como dice esta página.
