/-
  Principio 1: el valor sale de las relaciones.

  "Un nodo no vale por sí mismo ni por su nombre; vale por los hechos en que entra. Que dos
  cosas sean la misma es también una relación, que alguien declara."
  (`docs/spec/principios/fundamentos.md`, principio 1)
-/
import SldbSpec.Pasos
import SldbSpec.P7_NadaSeBorra

namespace SldbSpec

/-! ## Toda relación la declaró alguien -/

/-- Cada relación del grafo tiene un hecho declarado que dice que existe. -/
def Grafo.relsDeclaradas (g : Grafo) : Prop :=
  ∀ r ∈ g.relaciones, ∃ h ∈ g.hechos, h.sujeto = .relacion r.ident ∧ h.como = .declarado ∧
    h.dice = .existe

/-- Una relación solo aparece con `relacionar`, pedida por una persona o un agente. Crear
    nodos, anclar, decir, notar cambios, retirar o rehacer cálculos no relacionan nada. -/
theorem relacion_solo_por_relacionar (g : Grafo) (op : Op) (r : Relacion)
    (hr : r ∈ (g.paso op).relaciones) :
    r ∈ g.relaciones ∨
    (∃ au, op = .suma (.relacionar au r.tipo r.origen r.destino) ∧ au.esCalculo = false ∧
      r.ident = g.siguiente ∧
      (⟨.relacion r.ident, au, .declarado, g.reloj, .existe⟩ : Hecho) ∈ (g.paso op).hechos) := by
  cases op with
  | suma o =>
    cases o with
    | relacionar au t o d =>
      simp only [Grafo.paso, Grafo.aplicar, OpSuma.delta] at hr ⊢
      split at hr
      · rename_i hc
        simp at hr
        rcases hr with rfl | hr
        · right; exact ⟨au, rfl, hc.1, rfl, by simp [hc]⟩
        · exact Or.inl hr
      · simp [Delta.nada] at hr; exact Or.inl hr
    | crearNodo au =>
      left; simp only [Grafo.paso, Grafo.aplicar, OpSuma.delta] at hr
      split at hr <;> simpa [Delta.nada] using hr
    | anclar au d c h r' =>
      left; simp only [Grafo.paso, Grafo.aplicar, OpSuma.delta] at hr
      split at hr <;> simpa [Delta.nada] using hr
    | decir au s p t =>
      left; simp only [Grafo.paso, Grafo.aplicar, OpSuma.delta] at hr
      split at hr <;> simpa [Delta.nada] using hr
    | retirar au s =>
      left; simp only [Grafo.paso, Grafo.aplicar, OpSuma.delta] at hr
      split at hr <;> simpa [Delta.nada] using hr
    | notarCambio au n hu =>
      left; simp only [Grafo.paso, Grafo.aplicar, OpSuma.delta] at hr
      split at hr
      · simpa [Delta.nada] using hr
      · split at hr <;> simpa [Delta.nada] using hr
    | reanclar au n d c h r' m =>
      left; simp only [Grafo.paso, Grafo.aplicar, OpSuma.delta] at hr
      split at hr <;> simpa [Delta.nada] using hr
    | aceptar au h =>
      left; simp only [Grafo.paso, Grafo.aplicar, OpSuma.delta] at hr
      split at hr <;> simpa [Delta.nada] using hr
    | actuar regla ef s t =>
      left; simp only [Grafo.paso, Grafo.aplicar, OpSuma.delta] at hr
      split at hr
      · simpa [Delta.nada] using hr
      · split at hr <;> simpa [Delta.nada] using hr
  | descartar h => exact Or.inl hr
  | limpiarCalculados => exact Or.inl hr
  | recalcular c => exact Or.inl hr

/-- Ningún paso deja una relación sin su declaración. -/
theorem paso_relsDeclaradas (g : Grafo) (op : Op) (hd : g.relsDeclaradas) :
    (g.paso op).relsDeclaradas := by
  intro r hr
  rcases relacion_solo_por_relacionar g op r hr with h | ⟨au, _, _, _, hf⟩
  · obtain ⟨f, hf, r1, r2, r3⟩ := hd r h
    exact ⟨f, paso_firmes g op f hf (by simp [Hecho.firme, r2]), r1, r2, r3⟩
  · exact ⟨_, hf, rfl, rfl, rfl⟩

/-- En todo grafo construido desde el vacío, cada relación tiene quién la declaró. -/
theorem desde_vacio_relsDeclaradas (ops : List Op) : (Grafo.vacio.pasos ops).relsDeclaradas := by
  suffices h : ∀ g : Grafo, g.relsDeclaradas → (g.pasos ops).relsDeclaradas from
    h _ (by intro r hr; simp [Grafo.vacio] at hr)
  induction ops with
  | nil => intro g h; exact h
  | cons op ops ih => intro g h; exact ih _ (paso_relsDeclaradas g op h)

/-! ## "Es la misma que" -/

/-- `a` es la misma cosa que `b` si hay una relación de ese tipo entre ellas que no se ha
    retirado. El tipo "es la misma que" es un nodo que el núcleo no nombra: aquí es un
    parámetro.

    DECISIÓN PENDIENTE (concilio, etapa 1): si vale en los dos sentidos y si se encadena.
    Aquí vale solo en el sentido en que se declaró. -/
def Grafo.mismaQue (g : Grafo) (misma a b : Ident) : Prop :=
  ∃ r ∈ g.relaciones, r.tipo = misma ∧ r.origen = a ∧ r.destino = b ∧
    ¬ g.retirado (.relacion r.ident)

/-- Anclar dos veces lo mismo (mismo lugar, mismo contenido, misma huella, misma regla) da
    dos nodos distintos y no los declara la misma cosa. Juntarlos es otro paso, que alguien
    declara (README, "Entrar y volver a salir": anclar, juntar, sintetizar). -/
theorem anclar_igual_no_une (g : Grafo) (b : g.Bien) (au : Autor) (d c : String) (hu : Nat)
    (r : String) (hau : au.esCalculo = false) (misma : Ident) :
    let op := Op.suma (.anclar au d c hu r)
    let g1 := g.paso op
    let g2 := g1.paso op
    g.siguiente ∈ g2.nodos ∧ g1.siguiente ∈ g2.nodos ∧ g.siguiente ≠ g1.siguiente ∧
    ¬ g2.mismaQue misma g.siguiente g1.siguiente := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · simp [Grafo.paso, Grafo.aplicar, OpSuma.delta, hau]
  · simp [Grafo.paso, Grafo.aplicar, OpSuma.delta, hau]
  · simp [Grafo.paso, Grafo.aplicar]
  · intro ⟨x, hx, _, _, hd, _⟩
    have hx' : x ∈ g.relaciones := by
      simpa [Grafo.paso, Grafo.aplicar, OpSuma.delta, hau] using hx
    have := b.nodos_usados _ (b.extremos x hx').2.1
    rw [hd] at this
    simp [Grafo.paso, Grafo.aplicar] at this
    exact absurd (Nat.lt_of_succ_lt this) (Nat.lt_irrefl _)

/-- Una equivalencia retirada deja de valer, y la relación sigue en el grafo. -/
theorem misma_retirada_no_vale (g : Grafo) (misma a b : Ident) (r : Relacion)
    (hunica : ∀ x ∈ g.relaciones, x.tipo = misma → x.origen = a → x.destino = b → x = r)
    (hret : g.retirado (.relacion r.ident)) : ¬ g.mismaQue misma a b := by
  intro ⟨x, hx, h1, h2, h3, h4⟩
  rw [hunica x hx h1 h2 h3] at h4
  exact h4 hret

/-!
## Abierto

- **Un nombre vale dentro de su store.** estructuras.md, "Store": dos nombres iguales en dos
  stores no son la misma cosa, y que lo sean es una relación declarada. El modelo tiene un
  solo grafo: no hay nombres ni una relación que cruce stores. Falta decidir cómo se nombra un
  nodo de otro store (`docs/spec/mecanismos/stores-y-registro.md`).
- **Juntar y sintetizar.** Quién dice que dos anclajes dicen lo mismo, y cómo queda el nodo de
  significado enlazado a sus anclajes. Con lo que hay se puede escribir como `relacionar`,
  pero el spec no fija los tipos.
- **El enlace escrito dentro de un texto** (`criterios.md`, principio 1) tiene que aparecer
  entre las relaciones del nodo. Depende de cómo se lee una fuente: es de Árboles y Anclaje.
-/

end SldbSpec
