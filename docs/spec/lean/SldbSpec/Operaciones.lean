/-
  sldb: las operaciones del modelo de referencia.

  Es el modelo más simple que cumple el spec. No es cómo se implementa: es contra qué se
  compara una implementación. Cada operación toma un grafo y devuelve otro.

  Traduce `docs/spec/principios/README.md` ("Entrar y volver a salir", "Cuando el afuera se
  mueve", "Lo que resulta") y `docs/spec/estructuras.md` ("Hecho").
-/
import SldbSpec.Basico

namespace SldbSpec

/-- Crear un nodo. Toma la siguiente identidad libre y la gasta. -/
def Grafo.crearNodo (g : Grafo) : Grafo × Ident :=
  ({ g with nodos := g.siguiente :: g.nodos, siguiente := g.siguiente + 1 }, g.siguiente)

/-- Agregar un hecho. No toca nada más. -/
def Grafo.decir (g : Grafo) (h : Hecho) : Grafo :=
  { g with hechos := h :: g.hechos }

/-- Anclar una parte de afuera: nace un nodo, su ancla y el hecho de que se observó.
    "Un anclaje crea ese nodo y nada más" (README, "Entrar y volver a salir"). -/
def Grafo.anclar (g : Grafo) (autor : Autor) (donde : String) (huella : Nat) (regla : String)
    (t : Nat) : Grafo × Ident :=
  let n := g.siguiente
  ({ g with
      nodos := n :: g.nodos
      anclas := { nodo := n, donde, huella, regla, cuando := t } :: g.anclas
      hechos := { sujeto := .nodo n, autor, como := .observado, cuando := t,
                  dice := .texto donde } :: g.hechos
      siguiente := n + 1 }, n)

/-- Relacionar dos nodos con un tipo. Gasta una identidad para la relación. -/
def Grafo.relacionar (g : Grafo) (tipo origen destino : Ident) : Grafo × Ident :=
  ({ g with
      relaciones := { ident := g.siguiente, tipo, origen, destino } :: g.relaciones
      siguiente := g.siguiente + 1 }, g.siguiente)

/-- Retirar algo es decir que se retiró. El nodo sigue (README, "Cuando el afuera se mueve":
    "adentro no se borra"). -/
def Grafo.retirar (g : Grafo) (s : Sujeto) (autor : Autor) (t : Nat) : Grafo :=
  g.decir { sujeto := s, autor, como := .declarado, cuando := t, dice := .retirado }

/-- El sensor nota que lo de afuera ya no coincide. No modifica el ancla ni borra nada:
    agrega una observación. -/
def Grafo.notarCambio (g : Grafo) (n : Ident) (autor : Autor) (huellaNueva : Nat) (t : Nat) :
    Grafo :=
  g.decir { sujeto := .nodo n, autor, como := .observado, cuando := t,
            dice := .cambioAfuera huellaNueva }

/-- Anclar de nuevo un nodo que ya existe: es un hecho declarado, con autor, y un ancla más.
    El nodo es el mismo (README: "su dónde se actualiza cuando alguien la ancla de nuevo"). -/
def Grafo.reanclar (g : Grafo) (n : Ident) (autor : Autor) (donde : String) (huella : Nat)
    (regla : String) (t : Nat) : Grafo :=
  { g with
      anclas := { nodo := n, donde, huella, regla, cuando := t } :: g.anclas
      hechos := { sujeto := .nodo n, autor, como := .declarado, cuando := t,
                  dice := .texto donde } :: g.hechos }

/-- Quitar todo lo calculado. -/
def Grafo.limpiarCalculados (g : Grafo) : Grafo :=
  { g with hechos := g.noCalculados }

/-- Un cálculo: de lo que no es calculado saca hechos. Solo puede mirar lo no calculado, y
    lo que produce lleva la marca de calculado. -/
structure Calculo where
  derivar : List Hecho → List Hecho
  solo_calculados : ∀ hs, ∀ h ∈ derivar hs, h.como = .calculado

/-- Rehacer lo calculado: se quita lo que había y se deriva de nuevo. -/
def Grafo.recalcular (g : Grafo) (c : Calculo) : Grafo :=
  { g with hechos := c.derivar g.noCalculados ++ g.noCalculados }

/-- Descartar una propuesta. Lo propuesto sí se puede quitar (estructuras.md, tabla de
    "Hecho"). -/
def Grafo.descartar (g : Grafo) (h : Hecho) : Grafo :=
  { g with hechos := g.hechos.filter (fun x => !(x == h && x.como == .propuesto)) }

/-- Aceptar una propuesta: nace un hecho declarado, con el autor que la acepta. La propuesta
    no se reescribe. -/
def Grafo.aceptar (g : Grafo) (h : Hecho) (autor : Autor) (t : Nat) : Grafo :=
  g.decir { h with autor, como := .declarado, cuando := t }

end SldbSpec
