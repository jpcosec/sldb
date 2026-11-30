/-
  Principio 6: todo lo dicho es dicho por alguien.

  "Cada hecho tiene autor: una persona, un agente o un cálculo. Registrar algo no lo vuelve
  cierto." (`docs/spec/principios/fundamentos.md`, principio 6)

  Que todo hecho trae autor, forma de saberse y momento lo garantiza el tipo `Hecho`. Aquí va
  lo que el tipo no garantiza, como invariante que ningún paso rompe.

  `docs/spec/principios/criterios.md`, principio 6: rechaza "una relación registrada sin
  autor".
-/
import SldbSpec.Pasos
import SldbSpec.P7_NadaSeBorra

namespace SldbSpec

/-- Un cálculo no declara. Declaran una persona o un agente (README, "Lo que resulta": "es una
    relación que alguien declara, una persona o un agente [...] Un parecido que encuentra una
    máquina es una sugerencia hasta que alguien lo declara").

    DECISIÓN PENDIENTE (concilio, etapa 1): si un cálculo puede observar. Aquí sí: un sensor
    del sistema que nota un cambio es un cálculo. Lo que no puede es declarar. -/
def Grafo.autoriaBien (g : Grafo) : Prop :=
  ∀ h ∈ g.hechos, h.como = .declarado → h.autor.esCalculo = false

/-- Ningún hecho que agrega una operación es una declaración de un cálculo. -/
theorem delta_autoria (g : Grafo) (o : OpSuma) :
    ∀ h ∈ (o.delta g).hechos, h.como = .declarado → h.autor.esCalculo = false := by
  cases o with
  | crearNodo au =>
    simp only [OpSuma.delta]; split
    · simp [Delta.nada]
    · rename_i hc; intro h hh _; simp at hh; subst hh; simpa using hc
  | anclar au d c hu r =>
    simp only [OpSuma.delta]; split
    · simp [Delta.nada]
    · rename_i hc; intro h hh _; simp at hh
      rcases hh with rfl | rfl <;> simpa using hc
  | relacionar au t o d =>
    simp only [OpSuma.delta]; split
    · rename_i hc; intro h hh _; simp at hh; subst hh; exact hc.1
    · simp [Delta.nada]
  | decir au s p t =>
    simp only [OpSuma.delta]; split
    · rename_i hc; intro h hh hd; simp at hh; subst hh
      cases p with
      | true => simp at hd
      | false => exact hc.2 rfl
    · simp [Delta.nada]
  | retirar au s =>
    simp only [OpSuma.delta]; split
    · rename_i hc; intro h hh _; simp at hh; subst hh; exact hc.2
    · simp [Delta.nada]
  | notarCambio au n hu =>
    simp only [OpSuma.delta]; split
    · simp [Delta.nada]
    · split
      · intro h hh hd; simp at hh; subst hh; simp at hd
      · simp [Delta.nada]
  | reanclar au n d c hu r m =>
    simp only [OpSuma.delta]; split
    · rename_i hc; intro h hh _; simp at hh
      rcases hh with rfl | rfl <;> exact hc.2
    · simp [Delta.nada]
  | aceptar au h =>
    simp only [OpSuma.delta]; split
    · rename_i hc; intro x hx _; simp at hx; subst hx; exact hc.2.2
    · simp [Delta.nada]
  | actuar regla s t =>
    simp only [OpSuma.delta]; split
    · simp [Delta.nada]
    · split
      · intro h hh hd; simp at hh; subst hh; simp at hd
      · simp [Delta.nada]

/-- Ningún paso deja un hecho declarado por un cálculo. -/
theorem paso_autoria (g : Grafo) (op : Op) (ha : g.autoriaBien) : (g.paso op).autoriaBien := by
  intro h hh hd
  cases op with
  | suma o =>
    rcases suma_nada_o_aplica g o with e | e <;> rw [e] at hh
    · exact ha h hh hd
    · simp [Grafo.aplicar] at hh
      rcases hh with hh | hh
      · exact delta_autoria g o h hh hd
      · exact ha h hh hd
  | descartar x =>
    simp only [Grafo.paso] at hh
    split at hh
    · simp [List.mem_filter] at hh
      exact ha h hh.1 hd
    · exact ha h hh hd
  | limpiarCalculados =>
    simp [Grafo.paso, Grafo.limpio, Grafo.noCalculados, List.mem_filter] at hh
    exact ha h hh.1 hd
  | recalcular c =>
    simp [Grafo.paso, Grafo.noCalculados, List.mem_filter] at hh
    rcases hh with hh | hh
    · have := c.solo_calculados _ h hh; rw [this] at hd; cases hd
    · exact ha h hh.1 hd

theorem pasos_autoria (g : Grafo) (ops : List Op) (ha : g.autoriaBien) :
    (g.pasos ops).autoriaBien := by
  induction ops generalizing g with
  | nil => exact ha
  | cons op ops ih => exact ih _ (paso_autoria g op ha)

/-- En todo grafo construido desde el vacío, ningún cálculo declaró nada. -/
theorem desde_vacio_autoria (ops : List Op) : (Grafo.vacio.pasos ops).autoriaBien :=
  pasos_autoria _ ops (by intro h hh; simp [Grafo.vacio] at hh)

/-! ## Lo calculado lo firma un cálculo -/

/-- Todo hecho calculado lo firma un cálculo: una persona o un agente no "calculan". -/
def Grafo.calculoBien (g : Grafo) : Prop :=
  ∀ h ∈ g.hechos, h.como = .calculado → h.autor.esCalculo = true

/-- Ninguna operación que suma deja un hecho calculado: lo calculado solo entra al rehacer. -/
theorem delta_no_calcula (g : Grafo) (o : OpSuma) :
    ∀ h ∈ (o.delta g).hechos, h.como ≠ .calculado := by
  cases o <;> simp only [OpSuma.delta] <;> (repeat' split) <;> simp [Delta.nada]

theorem paso_calculoBien (g : Grafo) (op : Op) (ha : g.calculoBien) :
    (g.paso op).calculoBien := by
  intro h hh hd
  cases op with
  | suma o =>
    rcases suma_nada_o_aplica g o with e | e <;> rw [e] at hh
    · exact ha h hh hd
    · simp [Grafo.aplicar] at hh
      rcases hh with hh | hh
      · exact absurd hd (delta_no_calcula g o h hh)
      · exact ha h hh hd
  | descartar x =>
    simp only [Grafo.paso] at hh
    split at hh
    · simp [List.mem_filter] at hh
      exact ha h hh.1 hd
    · exact ha h hh hd
  | limpiarCalculados =>
    simp [Grafo.paso, Grafo.limpio, Grafo.noCalculados, List.mem_filter] at hh
    exact ha h hh.1 hd
  | recalcular c =>
    simp [Grafo.paso, Grafo.noCalculados, List.mem_filter] at hh
    rcases hh with hh | hh
    · exact c.por_calculo _ h hh
    · exact ha h hh.1 hd

/-! ## Las propuestas -/

/-- Aceptar una propuesta la deja en el grafo y agrega un hecho declarado por quien acepta.
    Solo se acepta algo que estaba propuesto. -/
theorem aceptar_no_reescribe (g : Grafo) (au : Autor) (h : Hecho) (hm : h ∈ g.hechos)
    (hp : h.como = .propuesto) (hau : au.esCalculo = false) :
    let g' := g.paso (.suma (.aceptar au h))
    h ∈ g'.hechos ∧
    ({ h with autor := au, como := .declarado, cuando := g.reloj } : Hecho) ∈ g'.hechos := by
  simp [Grafo.paso, Grafo.aplicar, OpSuma.delta, hm, hp, hau]

/-- Aceptar algo que no estaba propuesto no hace nada. -/
theorem aceptar_solo_propuestas (g : Grafo) (au : Autor) (h : Hecho)
    (hno : ¬ (h ∈ g.hechos ∧ h.como = .propuesto)) :
    (g.paso (.suma (.aceptar au h))).hechos = g.hechos := by
  have : ¬ (h ∈ g.hechos ∧ h.como = .propuesto ∧ au.esCalculo = false) :=
    fun ⟨a, b, _⟩ => hno ⟨a, b⟩
  simp [Grafo.paso, OpSuma.delta, this, Delta.nada]

/-- Un cálculo puede proponer, y lo propuesto no es declarado hasta que alguien lo acepta. -/
theorem calculo_propone (g : Grafo) (nombre t : String) (s : Sujeto) (hs : g.existe s) :
    (⟨s, .calculo nombre, .propuesto, g.reloj, .texto t⟩ : Hecho) ∈
      (g.paso (.suma (.decir (.calculo nombre) s true t))).hechos := by
  simp [Grafo.paso, Grafo.aplicar, OpSuma.delta, hs]

/-- Un cálculo que intenta declarar no deja nada. -/
theorem calculo_no_declara (g : Grafo) (nombre t : String) (s : Sujeto) :
    (g.paso (.suma (.decir (.calculo nombre) s false t))).hechos = g.hechos := by
  simp [Grafo.paso, OpSuma.delta, Autor.esCalculo, Delta.nada]

end SldbSpec
