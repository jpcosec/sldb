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

theorem delta_relaciones (g : Grafo) (o : OpSuma) :
    (o.delta g).relaciones = [] ∨ ∃ au t ori d, o = .relacionar au t ori d := by
  cases o with
  | relacionar au t ori d => exact Or.inr ⟨au, t, ori, d, rfl⟩
  | crearNodo au => left; simp only [OpSuma.delta]; split <;> simp [Delta.nada]
  | anclar au d c h r => left; simp only [OpSuma.delta]; split <;> simp [Delta.nada]
  | decir au s p t => left; simp only [OpSuma.delta]; split <;> simp [Delta.nada]
  | retirar au s => left; simp only [OpSuma.delta]; split <;> simp [Delta.nada]
  | notarCambio au n hu =>
    left; simp only [OpSuma.delta]
    split
    · simp [Delta.nada]
    · split <;> simp [Delta.nada]
  | reanclar au n d c h r m => left; simp only [OpSuma.delta]; split <;> simp [Delta.nada]
  | aceptar au h => left; simp only [OpSuma.delta]; split <;> simp [Delta.nada]
  | actuar regla s t =>
    left; simp only [OpSuma.delta]
    split
    · simp [Delta.nada]
    · split <;> simp [Delta.nada]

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
    rcases suma_nada_o_aplica g o with e | e
    · rw [e] at hr; exact Or.inl hr
    · rw [e] at hr
      simp [Grafo.aplicar] at hr
      rcases hr with hr | hr
      · rcases delta_relaciones g o with h0 | ⟨au, t, ori, d, rfl⟩
        · rw [h0] at hr; cases hr
        · simp only [OpSuma.delta] at hr
          split at hr
          · rename_i hc
            simp at hr
            subst hr
            right
            refine ⟨au, rfl, hc.1, rfl, ?_⟩
            rw [e]
            simp [Grafo.aplicar, OpSuma.delta, hc]
          · simp [Delta.nada] at hr
      · exact Or.inl hr
  | descartar h => simp only [Grafo.paso] at hr; split at hr <;> exact Or.inl hr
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
  · simp [Grafo.paso, Grafo.aplicar, OpSuma.delta, hau]
  · intro ⟨x, hx, _, _, hd, _⟩
    have hx' : x ∈ g.relaciones := by
      simpa [Grafo.paso, Grafo.aplicar, OpSuma.delta, hau] using hx
    have := b.nodos_usados _ (b.extremos x hx').2.1
    rw [hd] at this
    simp [Grafo.paso, Grafo.aplicar, OpSuma.delta, hau] at this
    exact absurd (Nat.lt_of_succ_lt this) (Nat.lt_irrefl _)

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
