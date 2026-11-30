/-
  sldb: las operaciones del modelo de referencia.

  Es el modelo más simple que cumple el spec. No es cómo se implementa: es contra qué se
  compara una implementación.

  Las operaciones son un conjunto cerrado (`Op`). Todo lo que le pasa al grafo es `paso g op`,
  así que "ninguna operación hace tal cosa" es un teorema sobre todas ellas, no sobre una lista
  escrita a mano (`docs/spec/principios/criterios.md`, nivel 2: "todo lo que se puede hacer
  con sldb es una operación suya").

  Casi todas solo agregan: son las `OpSuma`. Tres no: descartar una propuesta, limpiar lo
  calculado y rehacerlo.

  Son las operaciones del módulo Grafo y nada más. Anclar, notar un cambio y anclar de nuevo
  son de Anclaje, y "una regla actúa" es de Acción: se definen allá, como secuencias de estas.

  Una operación que no cumple su condición no hace nada. Decidir si eso se informa como
  hallazgo o como error es de quien la expone, no del modelo.
-/
import SldbSpec.Basico

namespace SldbSpec

/-- Lo que una operación agrega al grafo. -/
structure Delta where
  nodos : List Ident := []
  relaciones : List Relacion := []
  hechos : List Hecho := []

def Delta.nada : Delta := {}

/-- Aplicar un delta: agrega adelante, gasta una identidad y avanza el reloj. Gastar una
    identidad aunque el delta no cree un nodo es inofensivo: lo que no puede pasar es
    reutilizar una. Un delta vacío no se aplica (`Grafo.paso`). -/
def Grafo.aplicar (g : Grafo) (d : Delta) : Grafo :=
  { nodos := d.nodos ++ g.nodos
    relaciones := d.relaciones ++ g.relaciones
    hechos := d.hechos ++ g.hechos
    siguiente := g.siguiente + 1
    reloj := g.reloj + 1 }

/-- El hecho más viejo de una lista, por instante y no por posición. -/
def masViejo : List Hecho → Option Hecho
  | [] => none
  | h :: hs =>
    match masViejo hs with
    | none => some h
    | some k => if h.cuando < k.cuando then some h else some k

/-- Quién creó un nodo: el autor del hecho declarado más viejo que dice que existe. Lo
    calculado no puede cambiar esto: un cálculo no declara. Se elige por instante, no por el
    lugar en la lista, para que no dependa del orden en que un motor guarda los hechos. -/
def Grafo.creador (g : Grafo) (n : Ident) : Option Autor :=
  (masViejo (g.hechos.filter (fun h => h.sujeto == .nodo n && h.dice == .existe &&
    h.como == .declarado))).map (·.autor)

/-- Las operaciones que solo agregan. -/
inductive OpSuma where
  /-- Crear un nodo. Queda dicho quién lo creó. -/
  | crearNodo (au : Autor)
  /-- Relacionar dos nodos con un tipo. Queda dicho quién lo declaró. -/
  | relacionar (au : Autor) (tipo origen destino : Ident)
  /-- Declarar o proponer algo sobre un sujeto. -/
  | decir (au : Autor) (s : Sujeto) (propuesto : Bool) (t : String)
  /-- Retirar: decir que algo ya no va. -/
  | retirar (au : Autor) (s : Sujeto)
  /-- Anotar un dato que otro módulo trae: como observación, o como declaración. El grafo
      no lee la carga. Así entra lo que ve un sensor (Anclaje). Que detrás de una observación
      haya un sensor no lo garantiza el grafo: lo garantiza Anclaje sobre las operaciones del
      sistema (`Modulos/AnclajeModelo.lean`, `Sistema.lean`). -/
  | anotar (au : Autor) (s : Sujeto) (observado : Bool) (c : Carga)
  /-- Aceptar una propuesta: nace un hecho declarado. -/
  | aceptar (au : Autor) (h : Hecho)

/-- Qué agrega cada operación, dado el grafo. Si no cumple su condición, nada. -/
def OpSuma.delta (g : Grafo) : OpSuma → Delta
  | .crearNodo au =>
    if au.esCalculo then .nada else
    { nodos := [g.siguiente]
      hechos := [⟨.nodo g.siguiente, au, .declarado, g.reloj, .existe⟩] }
  | .relacionar au tipo origen destino =>
    if au.esCalculo = false ∧ tipo ∈ g.nodos ∧ origen ∈ g.nodos ∧ destino ∈ g.nodos then
      { relaciones := [⟨g.siguiente, tipo, origen, destino⟩]
        hechos := [⟨.relacion g.siguiente, au, .declarado, g.reloj, .existe⟩] }
    else .nada
  | .decir au s propuesto t =>
    if g.existe s ∧ (propuesto = false → au.esCalculo = false) then
      { hechos := [⟨s, au, if propuesto then .propuesto else .declarado, g.reloj, .texto t⟩] }
    else .nada
  | .retirar au s =>
    if g.existe s ∧ au.esCalculo = false then
      { hechos := [⟨s, au, .declarado, g.reloj, .retirado⟩] }
    else .nada
  | .anotar au s observado c =>
    if g.existe s ∧ (observado = false → au.esCalculo = false) then
      { hechos := [⟨s, au, if observado then .observado else .declarado, g.reloj, .dato c⟩] }
    else .nada
  | .aceptar au h =>
    if h ∈ g.hechos ∧ h.como = .propuesto ∧ au.esCalculo = false then
      { hechos := [{ h with autor := au, como := .declarado, cuando := g.reloj }] }
    else .nada

/-- Un cálculo: del grafo saca hechos calculados. Puede mirar nodos, relaciones y
    hechos, pero no lo que ya estaba calculado: por eso se puede rehacer. -/
structure Calculo where
  derivar : Grafo → List Hecho
  solo_calculados : ∀ g, ∀ h ∈ derivar g, h.como = .calculado
  /-- No mira lo calculado: dos grafos que solo difieren en eso dan lo mismo. -/
  no_mira_calculados : ∀ g g' : Grafo, g.nodos = g'.nodos → g.relaciones = g'.relaciones →
    g.noCalculados = g'.noCalculados → derivar g = derivar g'
  /-- Habla de cosas que existen. -/
  de_algo : ∀ g, ∀ h ∈ derivar g, g.existe h.sujeto
  /-- Lo firma un cálculo, no una persona ni un agente. -/
  por_calculo : ∀ g, ∀ h ∈ derivar g, h.autor.esCalculo = true

/-- Todas las operaciones. -/
inductive Op where
  | suma (o : OpSuma)
  /-- Descartar una propuesta. Lo propuesto sí se puede quitar. -/
  | descartar (h : Hecho)
  /-- Quitar todo lo calculado. -/
  | limpiarCalculados
  /-- Rehacer lo calculado. -/
  | recalcular (c : Calculo)

/-- El grafo sin sus hechos calculados. -/
def Grafo.limpio (g : Grafo) : Grafo :=
  { g with hechos := g.noCalculados }

/-- Un paso: lo único que le pasa al grafo. Una operación que no cumple su condición deja el
    grafo exactamente como estaba: no gasta una identidad ni avanza el reloj. -/
def Grafo.paso (g : Grafo) : Op → Grafo
  | .suma o => if (o.delta g).hechos = [] then g else g.aplicar (o.delta g)
  | .descartar h =>
    if h ∈ g.hechos ∧ h.como = .propuesto then
      { g with hechos := g.hechos.filter (fun x => !(x == h)), reloj := g.reloj + 1 }
    else g
  | .limpiarCalculados => { g.limpio with reloj := g.reloj + 1 }
  | .recalcular c =>
    { g with hechos := c.derivar g.limpio ++ g.noCalculados, reloj := g.reloj + 1 }

/-- Una secuencia de pasos. -/
def Grafo.pasos (g : Grafo) : List Op → Grafo
  | [] => g
  | op :: ops => (g.paso op).pasos ops

end SldbSpec
