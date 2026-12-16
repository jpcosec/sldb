# Aristas como máquina de estados: condiciones y efectos de transición

Estado (2026-11-06): contrato e implementación del nodo GO09 del plan
`desk/drawer/plans/grafo-operable`. Un `RelationDoc` declara una arista autorada; cuando la
arista es una transición, su efecto sobre el sujeto viaja con ella en `attributes`, y sldb lo
resuelve y lo aplica sin persistir. Las condiciones se escriben en el lenguaje de
[`rules-language.md`](rules-language.md). Fuera de este nodo: findings por arista y el orden
pinneado → reglas (GO08), el retiro de `sets_status`/`terminal` del YAML de deskops
(G_CONSUMER) y los shims (GO10).

## 1. La convención de `RelationDoc.attributes`

`attributes` es libre (multiplicidad, rol...), salvo tres claves con significado fijo:

| Clave | Valor | Significado |
|---|---|---|
| `sets` | mapa campo → valor | Lo que la transición escribe en el sujeto, p. ej. `{status: closed}`. Cada valor es un escalar YAML (`null` incluido) o una lista de escalares. |
| `terminal` | booleano | Marca de transición terminal; `take_transition` lleva el estado a `final` (§6). |
| `manual` | booleano | `take_transition` toma la arista solo si se nombra su tipo de relación (§6). |

Defaults: `attributes`, `sets` o `terminal` ausentes o `null` equivalen a `sets = {}` y
`terminal = false`. Las demás claves de `attributes` se conservan en el documento (y en
`metadata.attributes` de la arista del índice) y no entran a los efectos.

La convención es un validador pydantic de `RelationDoc`
(`sldb.models.transition_attributes.check_transition_attributes`): escribir un `RelationDoc`
que la viola, por cualquier vía de escritura (`create_document`, `save_document_payload`,
`sldb docs create|update`), levanta el `ValidationError` del modelo en el campo `attributes`
con el motivo. Se rechaza:

- `attributes` que no es un mapa;
- `sets` presente que no es un mapa;
- `terminal` o `manual` presente que no es booleano;
- un valor de `sets` que es un mapa;
- un valor de `sets` que es una lista con una lista dentro.

## 2. `{campo}` en los valores de `sets`

Los valores string de `sets` (y cada string de una lista de `sets`) admiten `{campo}` con la
sintaxis y la fuente de `where_subject` (`fill_braces`): el campo de primer nivel del payload
del sujeto. La sustitución deja un string: el escalar se escribe en su forma YAML
(`true`/`false`, números como YAML los escribe, p. ej. `3`, `1.5`, `1.0e+20`) y un string tal
cual, sin comillas ni escape; nunca el `repr` de Python. Ejemplo: `sets: {closed: "{done}"}`
con `done = True` da `closed = "true"`.

Un `{campo}` ausente, `null` o no escalar en el sujeto hace que la arista **no se cumpla**,
igual que en una condición. `sets: {x: null}` (null literal, sin llaves) sí es asignable y
escribe `null`.

## 3. `edges_holding` y `EdgeRecord.effects`

`sldb.api.edges_holding(store, export_id, subject, relation=None, ...)` devuelve las aristas
que salen de `export_id` cuya condición (la propia, o la de su tipo de relación) se cumple
sobre `subject`, evaluada con `payload_holds`. Cada `EdgeRecord` devuelto lleva:

```python
edge.effects == {"sets": {...resueltos...}, "terminal": bool}
```

Una arista sin `attributes` da `{"sets": {}, "terminal": False}`. La resolución vive en
`sldb.api.effects_of(attributes, subject)` (`None` cuando un `{campo}` no resuelve).

`EdgeRecord.effects` es opcional (default `None`) y solo lo llena `edges_holding`. Mientras
es `None` no aparece en `model_dump`, `model_dump_json` ni en ninguna salida: `edges_from`,
`edges_to`, `sldb edges show` y los shards del índice no cambian. GO08 agregará `findings` a
cada `EdgeRecord` sin tocar `effects`.

## 4. `apply_effects`

```python
sldb.api.apply_effects(subject: dict, effects: dict, model: type[StructuredNLDoc]) -> dict
```

Función pura: devuelve una copia del sujeto donde cada clave de `effects["sets"]` reemplaza
entera la clave de primer nivel del mismo nombre, o la agrega (sin fusión anidada). Valida el
payload completo resultante contra `model` y levanta su `ValidationError` si no valida; un
valor de `sets` que es un mapa o una lista anidada levanta `ValueError`. Nunca persiste.

`model` es la clase del modelo del sujeto. Quien solo tiene su `Model:name` la obtiene con el
resolutor de modelos del store (`sldb.api.load_registered_model(store, name, pythonpath).model_type`,
el mismo que usa la escritura de documentos); `apply_effects` no resuelve nombres.

## 5. Ejemplo

```yaml
# RelationDoc e-submit
source_id: State:open
target_id: State:review
relation_type: moves_to
condition: status = "open"
attributes:
  sets: {status: review, closed: "{done}"}
  terminal: false
```

```python
[edge] = api.edges_holding(store, "State:open", {"title": "i", "status": "open", "done": True}, "moves_to")
edge.effects  # {"sets": {"status": "review", "closed": "true"}, "terminal": False}
api.apply_effects(subject, edge.effects, Item)  # {..., "status": "review", "closed": "true"}
```

Pruebas: `test/components/sldb/edges/test_edge_effects.py`.

## 6. La máquina de estados de un modelo y `take_transition`

Pedidos C2 y "máquina de estados" de deskops (plan `deskops-plugin-de-sldb`). El vocabulario es
el de SCXML (W3C State Chart XML): un documento está en un estado, sale de él solo tomando una
transición, empieza en `initial` y una arista `terminal` lleva a `final`. El modelo lo declara:

```python
class Ticket(StructuredNLDoc):
    __state_machine__ = {"state": "state", "states": "State", "history": "history",
                         "initial": "open", "final": "closed", "relations": ["submits", "finishes"]}
```

- `state` (obligatorio): el campo con el estado, el nombre desnudo de un documento de `states`
  (`review` es `State:review`). El estado se resuelve local primero; si no, el único documento
  con ese nombre en un store enlazado directo (el paquete dueño del grafo).
- `states` (obligatorio): el modelo de los estados.
- `history` (opcional): un campo lista; cada transición agrega su tipo de relación, o
  `<relación>: <nota>`.
- `initial`, `final` (opcionales); `relations` (opcional): los tipos de relación que son
  transiciones (por defecto, cualquiera).

Registrar un modelo con una declaración mal formada falla (`SLDBModelError`,
`state_machine.machine_of`).

**`take_transition(store, document, relation=None, note=None, pythonpath=None, actor=None,
dry_run=False) -> TakenTransition`** (CLI `sldb edges take DOC [--relation R] [--note N]
[--dry-run]`, exit 0 si tomó una, 1 si no). Una transición es una arista autorada (un
`RelationDoc`) hacia un documento de `states`. La llamada lee el documento, toma las aristas
que salen de su estado cuya condición se cumple con sus reglas `on_transition`
(`edges_holding`; un error las bloquea todas), descarta las `manual` salvo que `relation` las
nombre, toma la primera, aplica sus `sets`, mueve `state` al destino (a `final` si es
`terminal`), agrega la entrada a `history` y lo escribe con un solo `save_document_payload`
(corre `on_write`, una transacción lo cubre). Devuelve el estado de origen y destino, la
relación, los `attributes` de la arista (el consumidor corre sus hooks después), los findings,
las aristas que esperan (`waiting`: relación, destino y condición) y los alerts de la escritura.
Un documento en `final`, o con un estado que no nombra ningún documento, es
`SLDBDocumentTargetError`.

**El estado solo cambia tomando una arista.** Cualquier otra escritura
(`save_document_payload`, `create_document`, `sldb docs update`, `fields set`) que cambie
`state` o `history` de un modelo con `__state_machine__` se rechaza con `SLDBValidationError`;
un documento nuevo solo puede nacer con `state` vacío o en `initial`, sin historia.

## 7. `sldb edges states-check --since REV [--until REV]`

Lo que la escritura no ve (un archivo editado a mano y commiteado) lo ve el CI sobre la
historia de git (`sldb.api.state_history_check`). Para cada documento de un modelo con
`__state_machine__` que el rango cambió, lee el payload en ambos extremos (`git show`) y exige
que la historia solo haya crecido, que cada entrada agregada sea una arista autorada que sale
del estado en que estaba y que tomarlas en orden lleve al estado actual (`terminal` lleva a
`final`). Sin campo `history`, que una arista autorada una el estado viejo y el nuevo. Un
documento nuevo en el rango parte de `initial`. Cada quiebre es un error
`states/untaken-change` y el comando sale 1. Las aristas son las del grafo actual.

Pruebas: `test/components/sldb/edges/test_take_transition.py`.

## 8. Extremos dentro de un documento (AD06)

`source_id` y `target_id` de un `RelationDoc` aceptan, además de un export id (`Model:name`,
`store:Model:name`) y de `file:<ruta>`, cualquier dirección estructural de
`docs/addressability_model.md` que caiga dentro de un documento:

| Extremo escrito | Nodo de la arista | Ruta guardada en la arista |
|---|---|---|
| `Spec:a` o `st/Spec/a` | `st/Spec/a` | ninguna |
| `st/Spec/a/owner` | `st/Spec/a` | `owner` |
| `st/Spec/a/rows/2/status` | `st/Spec/a` | `rows/2/status` |
| `st/Spec/a#scope` | `st/Spec/a` | `#scope` |

La arista termina en el nodo del documento y lleva la ruta interna en su metadata
(`source_path`, `target_path`), así que el chequeo contra el `RelationTypeDoc` lee el modelo
del documento y una arista de documento a documento no cambia. `sldb edges check` reporta con
el código `path` una ruta que el documento no tiene: un valor ausente en su payload o una
sección que no existe.
