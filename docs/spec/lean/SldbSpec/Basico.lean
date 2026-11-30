/-
  sldb: lo que hay adentro.

  Traduce `docs/spec/estructuras.md` ("Lo que hay adentro", "Cómo se toca con el afuera") y
  `docs/spec/principios/README.md` ("Adentro", "Afuera, y los sensores").

  Adentro hay nodos, relaciones y hechos, y nada más. Aquí solo se definen las piezas. Las
  operaciones están en `Operaciones.lean` y lo que tiene que cumplirse en `P1` a `P8` y
  `Nivel2`.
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

/-- Lo que un hecho dice. El núcleo no interpreta el texto libre. Sí distingue los pocos
    dichos de los que dependen los principios: que algo existe, qué se vio afuera, que lo de
    afuera cambió o desapareció, que algo se retiró y que se ancló de nuevo.

    DECISIÓN PENDIENTE (concilio, etapa 1): si el núcleo conoce estos dichos, tiene tipos de
    hecho propios; si fueran texto, no podría ver que algo se retiró ni que algo cambió. -/
inductive Dicho where
  | texto (t : String)
  | existe
  | visto (contenido : String) (huella : Nat)
  /-- Lo de afuera ya no coincide. `none` es que la parte desapareció. -/
  | cambio (huella : Option Nat)
  | retirado
  | reanclado (motivo : String)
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

/-- Un ancla: el punto donde un nodo está atado a una parte de afuera. Es el sensor.
    Recuerda dónde estaba la parte, qué se vio (el contenido y su huella) y con qué regla se
    leyó. -/
structure Ancla where
  nodo : Ident
  donde : String
  contenido : String
  huella : Nat
  regla : String
  cuando : Nat
  deriving DecidableEq, Repr

/-- El grafo. `siguiente` es la próxima identidad libre y `reloj` el próximo instante. Las
    listas llevan lo más nuevo adelante. -/
structure Grafo where
  nodos : List Ident
  relaciones : List Relacion
  hechos : List Hecho
  anclas : List Ancla
  siguiente : Ident
  reloj : Nat
  deriving Repr

/-- El grafo vacío. El núcleo no trae ningún nodo, clase, eje ni tipo de relación
    (JP, 2026-11-27: "no le pongas nombres a los nodos en el núcleo"). -/
def Grafo.vacio : Grafo :=
  { nodos := [], relaciones := [], hechos := [], anclas := [], siguiente := 0, reloj := 0 }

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

/-- El ancla vigente de un nodo: la más nueva. -/
def Grafo.anclaVigente (g : Grafo) (n : Ident) : Option Ancla :=
  g.anclas.find? (fun a => a.nodo == n)

/-- Un grafo bien formado. -/
structure Grafo.Bien (g : Grafo) : Prop where
  /-- Toda identidad de nodo usada es menor que la siguiente libre. -/
  nodos_usados : ∀ i ∈ g.nodos, i < g.siguiente
  /-- Lo mismo para las relaciones. -/
  rels_usadas : ∀ r ∈ g.relaciones, r.ident < g.siguiente
  /-- Los dos extremos y el tipo de una relación son nodos. -/
  extremos : ∀ r ∈ g.relaciones, r.origen ∈ g.nodos ∧ r.destino ∈ g.nodos ∧ r.tipo ∈ g.nodos
  /-- Un ancla ata a un nodo que existe. -/
  anclas_en_nodos : ∀ a ∈ g.anclas, a.nodo ∈ g.nodos
  /-- Todo hecho habla de algo que existe. -/
  hechos_de_algo : ∀ h ∈ g.hechos, g.existe h.sujeto
  /-- Todo hecho que no es calculado, y toda ancla, son anteriores al reloj. La fecha de un
      hecho calculado la pone el cálculo y no se le cree: lo calculado no tiene autoridad. -/
  hechos_antes : ∀ h ∈ g.hechos, h.como ≠ .calculado → h.cuando < g.reloj
  anclas_antes : ∀ a ∈ g.anclas, a.cuando < g.reloj
  /-- Una identidad nombra un solo nodo, y una sola relación (estructuras.md, "Nodo": "única
      dentro de su store"). -/
  nodos_unicos : g.nodos.Nodup
  rels_unicas : (g.relaciones.map (·.ident)).Nodup

end SldbSpec
