/-
  sldb: lo que hay adentro.

  Traduce `docs/spec/estructuras.md` ("Lo que hay adentro") y
  `docs/spec/principios/README.md` ("Adentro").

  Adentro hay nodos, relaciones y hechos, y nada más. Aquí solo se definen las piezas. Las
  operaciones están en `Operaciones.lean` y lo que tiene que cumplirse en `P1` a `P8` y
  `Nivel2`.

  Este es el modelo del módulo Grafo. No conoce fuentes, anclas ni reglas: lo que otro módulo
  necesita guardar en un nodo llega como una carga (`Carga`) que el grafo guarda sin leer. El
  ancla es de Anclaje (`Modulos/AnclajeModelo.lean`).
-/
namespace SldbSpec

/-- La identidad de un nodo o de una relación. No dice nada de su contenido. -/
abbrev Ident := Nat

/-- Quién dice algo (principio 6): una persona, un agente o un cálculo. -/
inductive Autor where
  | persona (nombre : String)
  | agente (nombre : String)
  | calculo (nombre : String)
  deriving DecidableEq, Repr

/-- Un autor que es un cálculo. -/
def Autor.esCalculo : Autor → Bool
  | .calculo _ => true
  | _ => false

/-- Cómo se supo un hecho (estructuras.md, "Hecho"). -/
inductive Como where
  | observado   -- se vio afuera, por un ancla
  | declarado   -- alguien lo dijo
  | propuesto   -- espera que alguien lo declare o lo descarte
  | calculado   -- lo produjo el sistema; se puede rehacer
  deriving DecidableEq, Repr

/-- De qué se dice un hecho: de un nodo o de una relación. -/
inductive Sujeto where
  | nodo (i : Ident)
  | relacion (i : Ident)
  deriving DecidableEq, Repr

/-- Una carga: un dato que otro módulo deja en el grafo. El grafo la guarda y la devuelve
    igual. No tiene ninguna función que la lea: `clase` es el nombre que le puso su dueño, y
    los textos y los números son suyos. JP: un nodo es un recipiente que lleva cosas, y el
    núcleo no les pone nombre. -/
structure Carga where
  clase : String
  textos : List String
  numeros : List Nat
  deriving DecidableEq, Repr

/-- Lo que un hecho dice. El grafo no interpreta el texto libre ni las cargas. Sí distingue
    los dos dichos de los que dependen sus propios invariantes: que algo existe y que algo se
    retiró.

    DECISIÓN PENDIENTE (12 de `README.md`): el grafo conoce "existe" y "retirado". "Cambió
    afuera" ya no es del grafo: es una carga de Anclaje. -/
inductive Dicho where
  | texto (t : String)
  | existe
  | retirado
  /-- Un dato de otro módulo, guardado sin interpretar. -/
  | dato (c : Carga)
  deriving DecidableEq, Repr

/-- Un hecho: lo que se dice de un nodo o de una relación, con quién, cómo y cuándo.
    `cuando` no lo pone quien llama: lo pone el reloj del grafo (`Operaciones.lean`).

    ABIERTO: estructuras.md pide además "en qué se apoya" y el "papel" del hecho. Aquí el
    apoyo es una relación entre nodos (`P7_Sosten.lean`), no un campo del hecho. Ver
    `README.md`, "Decisiones pendientes". -/
structure Hecho where
  sujeto : Sujeto
  autor : Autor
  como : Como
  cuando : Nat
  dice : Dicho
  deriving DecidableEq, Repr

/-- Una relación: un vínculo con tipo entre dos nodos. El tipo es un nodo (principio 4). -/
structure Relacion where
  ident : Ident
  tipo : Ident
  origen : Ident
  destino : Ident
  deriving DecidableEq, Repr

/-- El grafo. `siguiente` es la próxima identidad libre y `reloj` el próximo instante. Las
    listas llevan lo más nuevo adelante. -/
structure Grafo where
  nodos : List Ident
  relaciones : List Relacion
  hechos : List Hecho
  siguiente : Ident
  reloj : Nat
  deriving Repr

/-- El grafo vacío. El núcleo no trae ningún nodo, clase, eje ni tipo de relación
    (JP, 2026-11-27: "no le pongas nombres a los nodos en el núcleo"). -/
def Grafo.vacio : Grafo :=
  { nodos := [], relaciones := [], hechos := [], siguiente := 0, reloj := 0 }

/-- El sujeto existe en el grafo. -/
def Grafo.existe (g : Grafo) : Sujeto → Prop
  | .nodo i => i ∈ g.nodos
  | .relacion i => ∃ r ∈ g.relaciones, r.ident = i

instance (g : Grafo) (s : Sujeto) : Decidable (g.existe s) := by
  cases s <;> simp only [Grafo.existe] <;> exact inferInstance

/-- Un hecho que no se puede rehacer: observado o declarado. -/
def Hecho.firme (h : Hecho) : Bool :=
  h.como == .observado || h.como == .declarado

/-- Los hechos que no son calculados. -/
def Grafo.noCalculados (g : Grafo) : List Hecho :=
  g.hechos.filter (fun h => h.como != .calculado)

/-- Está retirado: hay un hecho declarado que lo dice. El sujeto sigue en el grafo. -/
def Grafo.retirado (g : Grafo) (s : Sujeto) : Prop :=
  ∃ h ∈ g.hechos, h.sujeto = s ∧ h.dice = .retirado ∧ h.como = .declarado

instance (g : Grafo) (s : Sujeto) : Decidable (g.retirado s) := by
  simp only [Grafo.retirado]; exact inferInstance

/-- Un grafo bien formado. Tiene dos partes. La de estructura (`extremos`, `hechos_de_algo`,
    y que una identidad nombra una sola cosa) es `Grafo.Estructura` y vale salvo renombrar
    (`Equivalencia.lean`). La de contadores (`nodos_usados`, `rels_usadas`, `hechos_antes`) habla
    de `siguiente` y `reloj`, que son del modelo: en un motor la reemplazan los contratos de
    `PuertoIdentidades` y `PuertoReloj`. -/
structure Grafo.Bien (g : Grafo) : Prop where
  /-- Toda identidad de nodo usada es menor que la siguiente libre. -/
  nodos_usados : ∀ i ∈ g.nodos, i < g.siguiente
  /-- Lo mismo para las relaciones. -/
  rels_usadas : ∀ r ∈ g.relaciones, r.ident < g.siguiente
  /-- Los dos extremos y el tipo de una relación son nodos. -/
  extremos : ∀ r ∈ g.relaciones, r.origen ∈ g.nodos ∧ r.destino ∈ g.nodos ∧ r.tipo ∈ g.nodos
  /-- Todo hecho habla de algo que existe. -/
  hechos_de_algo : ∀ h ∈ g.hechos, g.existe h.sujeto
  /-- Todo hecho que no es calculado es anterior al reloj. La fecha de un
      hecho calculado la pone el cálculo y no se le cree: lo calculado no tiene autoridad. -/
  hechos_antes : ∀ h ∈ g.hechos, h.como ≠ .calculado → h.cuando < g.reloj
  /-- Una identidad nombra un solo nodo, y una sola relación (estructuras.md, "Nodo": "única
      dentro de su store"). -/
  nodos_unicos : g.nodos.Nodup
  rels_unicas : (g.relaciones.map (·.ident)).Nodup

/-- La parte de un grafo bien formado que no habla de contadores, del orden de las listas ni
    de repeticiones. -/
structure Grafo.Estructura (g : Grafo) : Prop where
  extremos : ∀ r ∈ g.relaciones, r.origen ∈ g.nodos ∧ r.destino ∈ g.nodos ∧ r.tipo ∈ g.nodos
  hechos_de_algo : ∀ h ∈ g.hechos, g.existe h.sujeto
  /-- Una identidad nombra una sola relación. -/
  rels_una : ∀ r ∈ g.relaciones, ∀ r' ∈ g.relaciones, r.ident = r'.ident → r = r'

end SldbSpec
