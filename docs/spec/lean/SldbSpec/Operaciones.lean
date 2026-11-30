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
  anclas : List Ancla := []

def Delta.nada : Delta := {}

/-- Aplicar un delta: agrega adelante, gasta una identidad y avanza el reloj. Gastar una
    identidad aunque el delta no cree un nodo es inofensivo: lo que no puede pasar es
    reutilizar una. Un delta vacío no se aplica (`Grafo.paso`). -/
def Grafo.aplicar (g : Grafo) (d : Delta) : Grafo :=
  { nodos := d.nodos ++ g.nodos
    relaciones := d.relaciones ++ g.relaciones
    hechos := d.hechos ++ g.hechos
    anclas := d.anclas ++ g.anclas
    siguiente := g.siguiente + 1
    reloj := g.reloj + 1 }

/-- Quién creó un nodo: el autor del hecho declarado que dice que existe. Lo calculado no
    puede cambiar esto: un cálculo no declara. -/
def Grafo.creador (g : Grafo) (n : Ident) : Option Autor :=
  (g.hechos.find? (fun h => h.sujeto == .nodo n && h.dice == .existe &&
    h.como == .declarado)).map (·.autor)

/-- Las operaciones que solo agregan. -/
inductive OpSuma where
  /-- Crear un nodo. Queda dicho quién lo creó. -/
  | crearNodo (au : Autor)
  /-- Anclar una parte de afuera: nace un nodo, su ancla y lo que se vio. -/
  | anclar (au : Autor) (donde contenido : String) (huella : Nat) (regla : String)
  /-- Relacionar dos nodos con un tipo. Queda dicho quién lo declaró. -/
  | relacionar (au : Autor) (tipo origen destino : Ident)
  /-- Declarar o proponer algo sobre un sujeto. -/
  | decir (au : Autor) (s : Sujeto) (propuesto : Bool) (t : String)
  /-- Retirar: decir que algo ya no va. -/
  | retirar (au : Autor) (s : Sujeto)
  /-- El sensor nota que lo de afuera ya no coincide con lo que el ancla vio. -/
  | notarCambio (au : Autor) (n : Ident) (huella : Option Nat)
  /-- Anclar de nuevo un nodo que ya existe, con motivo. -/
  | reanclar (au : Autor) (n : Ident) (donde contenido : String) (huella : Nat)
      (regla motivo : String)
  /-- Aceptar una propuesta: nace un hecho declarado. -/
  | aceptar (au : Autor) (h : Hecho)
  /-- Una regla actúa: deja una propuesta, firmada por quien creó la regla.

      DECISIÓN PENDIENTE: lo único que una regla hace aquí es proponer. Los otros efectos que
      nombra `docs/spec/abiertos/hooks.md` (sin aprobar) ya son operaciones propias: calcular
      es `recalcular`, observar es `notarCambio` y rechazar es `Grafo.pedir`. Que una regla
      pueda declarar, es decir corregir sola, es de JP. -/
  | actuar (regla : Ident) (s : Sujeto) (t : String)

/-- Qué agrega cada operación, dado el grafo. Si no cumple su condición, nada. -/
def OpSuma.delta (g : Grafo) : OpSuma → Delta
  | .crearNodo au =>
    if au.esCalculo then .nada else
    { nodos := [g.siguiente]
      hechos := [⟨.nodo g.siguiente, au, .declarado, g.reloj, .existe⟩] }
  | .anclar au donde contenido huella regla =>
    if au.esCalculo then .nada else
    { nodos := [g.siguiente]
      anclas := [⟨g.siguiente, donde, contenido, huella, regla, g.reloj⟩]
      hechos := [⟨.nodo g.siguiente, au, .observado, g.reloj, .visto contenido huella⟩,
                 ⟨.nodo g.siguiente, au, .declarado, g.reloj, .existe⟩] }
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
  | .notarCambio au n huella =>
    match g.anclaVigente n with
    | none => .nada
    | some an =>
      if n ∈ g.nodos ∧ huella ≠ some an.huella then
        { hechos := [⟨.nodo n, au, .observado, g.reloj, .cambio huella⟩] }
      else .nada
  | .reanclar au n donde contenido huella regla motivo =>
    if n ∈ g.nodos ∧ au.esCalculo = false then
      { anclas := [⟨n, donde, contenido, huella, regla, g.reloj⟩]
        hechos := [⟨.nodo n, au, .observado, g.reloj, .visto contenido huella⟩,
                   ⟨.nodo n, au, .declarado, g.reloj, .reanclado motivo⟩] }
    else .nada
  | .aceptar au h =>
    if h ∈ g.hechos ∧ h.como = .propuesto ∧ au.esCalculo = false then
      { hechos := [{ h with autor := au, como := .declarado, cuando := g.reloj }] }
    else .nada
  | .actuar regla s t =>
    match g.creador regla with
    | none => .nada
    | some au =>
      if g.existe s ∧ ¬ g.retirado (.nodo regla) then
        { hechos := [⟨s, au, .propuesto, g.reloj, .texto t⟩] }
      else .nada

/-- Un cálculo: del grafo saca hechos calculados. Puede mirar nodos, relaciones, anclas y
    hechos, pero no lo que ya estaba calculado: por eso se puede rehacer. -/
structure Calculo where
  derivar : Grafo → List Hecho
  solo_calculados : ∀ g, ∀ h ∈ derivar g, h.como = .calculado
  /-- No mira lo calculado: dos grafos que solo difieren en eso dan lo mismo. -/
  no_mira_calculados : ∀ g g' : Grafo, g.nodos = g'.nodos → g.relaciones = g'.relaciones →
    g.anclas = g'.anclas → g.noCalculados = g'.noCalculados → derivar g = derivar g'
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
