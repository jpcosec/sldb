/-
  sldb: lo que hay adentro.

  Traduce `docs/spec/estructuras.md` ("Lo que hay adentro", "Cómo se toca con el afuera") y
  `docs/spec/principios/README.md` ("Adentro", "Afuera, y los sensores").

  Adentro hay nodos, relaciones y hechos, y nada más. Aquí solo se definen las piezas. Lo que
  tiene que cumplirse está en los archivos `P1` a `P8` y `Nivel2`.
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

/-- Lo que un hecho dice. El núcleo no interpreta el texto libre; sí distingue dos cosas que
    el spec nombra: que algo se retiró y que un ancla dejó de coincidir. -/
inductive Dicho where
  | texto (t : String)
  | retirado
  | cambioAfuera (huella : Nat)
  deriving DecidableEq, Repr

/-- Un hecho: lo que se dice de un nodo o de una relación, con quién, cómo y cuándo. -/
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

/-- Un ancla: el punto donde un nodo está atado a una parte de afuera. Es el sensor. -/
structure Ancla where
  nodo : Ident
  donde : String      -- cómo encontrar la parte ahora
  huella : Nat        -- marca corta de lo que se vio
  regla : String      -- con qué regla se leyó
  cuando : Nat
  deriving DecidableEq, Repr

/-- El grafo. `siguiente` es la próxima identidad libre: toda identidad usada es menor. -/
structure Grafo where
  nodos : List Ident
  relaciones : List Relacion
  hechos : List Hecho
  anclas : List Ancla
  siguiente : Ident
  deriving Repr

/-- El grafo vacío. El núcleo no trae ningún nodo, clase, eje ni tipo de relación
    (JP, 2026-11-27: "no le pongas nombres a los nodos en el núcleo"). -/
def Grafo.vacio : Grafo :=
  { nodos := [], relaciones := [], hechos := [], anclas := [], siguiente := 0 }

/-- Un hecho que no se puede rehacer: observado o declarado. -/
def Hecho.firme (h : Hecho) : Bool :=
  h.como == .observado || h.como == .declarado

/-- Los hechos que adentro nunca se borran. -/
def Grafo.firmes (g : Grafo) : List Hecho :=
  g.hechos.filter Hecho.firme

/-- Los hechos que no son calculados. -/
def Grafo.noCalculados (g : Grafo) : List Hecho :=
  g.hechos.filter (fun h => h.como != .calculado)

/-- Un grafo bien formado. Es lo mínimo para que lo demás tenga sentido. -/
structure Grafo.Bien (g : Grafo) : Prop where
  /-- Toda identidad de nodo usada es menor que la siguiente libre. -/
  nodos_usados : ∀ i ∈ g.nodos, i < g.siguiente
  /-- Lo mismo para las relaciones. -/
  rels_usadas : ∀ r ∈ g.relaciones, r.ident < g.siguiente
  /-- Los dos extremos y el tipo de una relación son nodos. -/
  extremos : ∀ r ∈ g.relaciones, r.origen ∈ g.nodos ∧ r.destino ∈ g.nodos ∧ r.tipo ∈ g.nodos
  /-- Un ancla ata a un nodo que existe. -/
  anclas_en_nodos : ∀ a ∈ g.anclas, a.nodo ∈ g.nodos

end SldbSpec
