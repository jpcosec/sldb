/-
  Principio 3: hay un adentro y un afuera, y el afuera perturba pero no instruye.

  "Adentro hay una red con topología propia, y solo ella tiene identidad."
  (`docs/spec/principios/fundamentos.md`, principio 3)

  estructuras.md, "Nodo": la identidad es "estable, única dentro de su store, nunca
  reutilizada. No depende de su contenido, de su nombre ni de dónde está algo afuera".
-/
import SldbSpec.Pasos

namespace SldbSpec

/-! ## Un nodo es ese nodo y lo sigue siendo -/

/-- Ningún paso quita un nodo. -/
theorem paso_nodos (g : Grafo) (op : Op) (i : Ident) (hi : i ∈ g.nodos) :
    i ∈ (g.paso op).nodos := by
  cases op <;> simp [Grafo.paso, Grafo.aplicar, Grafo.limpio, hi]

theorem pasos_nodos (g : Grafo) (ops : List Op) (i : Ident) (hi : i ∈ g.nodos) :
    i ∈ (g.pasos ops).nodos := by
  induction ops generalizing g with
  | nil => exact hi
  | cons op ops ih => exact ih _ (paso_nodos g op i hi)

/-! ## La identidad no se reutiliza -/

/-- La identidad libre nunca retrocede. -/
theorem paso_siguiente (g : Grafo) (op : Op) : g.siguiente ≤ (g.paso op).siguiente := by
  cases op <;> simp [Grafo.paso, Grafo.aplicar, Grafo.limpio]

/-- Un nodo que aparece en un paso lleva la identidad que estaba libre. -/
theorem paso_nodo_nuevo (g : Grafo) (b : g.Bien) (op : Op) (i : Ident)
    (hi : i ∈ (g.paso op).nodos) : i ∈ g.nodos ∨ i = g.siguiente := by
  cases op with
  | suma o =>
    simp [Grafo.paso, Grafo.aplicar] at hi
    rcases hi with hi | hi
    · exact Or.inr ((delta_ok g b o).nodos i hi)
    · exact Or.inl hi
  | descartar h => exact Or.inl hi
  | limpiarCalculados => exact Or.inl hi
  | recalcular c => exact Or.inl hi

/-- Un nodo nuevo nunca toma la identidad de uno que ya estaba. Junto con `paso_nodos` (nadie
    se va) da que una identidad nombra siempre al mismo nodo.

    Vale porque el modelo no tiene la "limpieza aparte, posterior y pedida" que el README
    nombra para quitar nodos sin apoyo. Con ella, lo que seguiría protegiendo la identidad es
    `paso_siguiente`. Ver `README.md`, "Decisiones pendientes". -/
theorem identidad_no_se_reutiliza (g : Grafo) (b : g.Bien) (op : Op) (i : Ident)
    (hnuevo : i ∈ (g.paso op).nodos) (hno : i ∉ g.nodos) : ∀ j ∈ g.nodos, j < i := by
  intro j hj
  rcases paso_nodo_nuevo g b op i hnuevo with h | h
  · exact absurd h hno
  · rw [h]; exact b.nodos_usados j hj

/-! ## Anclar crea un nodo y nada más -/

/-- Lo que hace anclar, cuando lo pide una persona o un agente: un nodo, su ancla, lo que se
    vio y quién lo marcó. Ninguna relación. JP, 2026-11-27: "un anclaje crea solo un nodo". -/
theorem anclar_un_nodo (g : Grafo) (au : Autor) (donde contenido : String) (hu : Nat)
    (regla : String) (hau : au.esCalculo = false) :
    let g' := g.paso (.suma (.anclar au donde contenido hu regla))
    g'.nodos = g.siguiente :: g.nodos ∧
    g'.relaciones = g.relaciones ∧
    g'.anclaVigente g.siguiente = some ⟨g.siguiente, donde, contenido, hu, regla, g.reloj⟩ := by
  simp [Grafo.paso, Grafo.aplicar, OpSuma.delta, hau, Grafo.anclaVigente]

/-- Ningún paso crea más de un nodo. -/
theorem paso_a_lo_mas_un_nodo (g : Grafo) (op : Op) :
    (g.paso op).nodos.length ≤ g.nodos.length + 1 := by
  cases op with
  | suma o =>
    cases o <;> simp [Grafo.paso, Grafo.aplicar, OpSuma.delta] <;>
      (repeat' split) <;> simp [Delta.nada] <;> exact Nat.le_of_eq (Nat.add_comm _ _)
  | descartar h => simp [Grafo.paso]
  | limpiarCalculados => simp [Grafo.paso, Grafo.limpio]
  | recalcular c => simp [Grafo.paso]

/-! ## El afuera perturba pero no instruye -/

/-- Notar un cambio afuera no toca nodos, relaciones ni anclas. A lo más agrega un hecho
    observado. Qué se sigue de eso lo decide la red (`P7_Sosten.lean`), no el archivo. -/
theorem notarCambio_solo_observa (g : Grafo) (au : Autor) (n : Ident) (hu : Option Nat) :
    let g' := g.paso (.suma (.notarCambio au n hu))
    g'.nodos = g.nodos ∧ g'.relaciones = g.relaciones ∧ g'.anclas = g.anclas ∧
    (g'.hechos = g.hechos ∨
      g'.hechos = ⟨.nodo n, au, .observado, g.reloj, .cambio hu⟩ :: g.hechos) := by
  simp only [Grafo.paso, Grafo.aplicar, OpSuma.delta]
  split
  · simp [Delta.nada]
  · split <;> simp [Delta.nada]

/-- El sensor no inventa: si la huella que trae es la misma que el ancla vio, no pasa nada. -/
theorem misma_huella_no_es_cambio (g : Grafo) (au : Autor) (n : Ident) (an : Ancla)
    (hv : g.anclaVigente n = some an) :
    (g.paso (.suma (.notarCambio au n (some an.huella)))).hechos = g.hechos := by
  simp [Grafo.paso, Grafo.aplicar, OpSuma.delta, hv, Delta.nada]

/-- Un nodo sin ancla no siente nada: "sldb siente del afuera solo lo que tiene sensor". -/
theorem sin_ancla_no_siente (g : Grafo) (au : Autor) (n : Ident) (hu : Option Nat)
    (hv : g.anclaVigente n = none) :
    (g.paso (.suma (.notarCambio au n hu))).hechos = g.hechos := by
  simp [Grafo.paso, Grafo.aplicar, OpSuma.delta, hv, Delta.nada]

/-- No hay reconexión sola. Las anclas solo cambian al anclar o al anclar de nuevo; ningún
    otro paso las toca (JP, 2026-11-27: "la reconexión es consecuencia de un anclaje nuevo,
    no es algo que se busque activamente"). -/
theorem anclas_solo_por_anclaje (g : Grafo) (op : Op) :
    (g.paso op).anclas = g.anclas ∨
    (∃ au d c h r, op = .suma (.anclar au d c h r)) ∨
    (∃ au n d c h r m, op = .suma (.reanclar au n d c h r m)) := by
  cases op with
  | suma o =>
    cases o with
    | anclar au d c h r => exact Or.inr (Or.inl ⟨au, d, c, h, r, rfl⟩)
    | reanclar au n d c h r m => exact Or.inr (Or.inr ⟨au, n, d, c, h, r, m, rfl⟩)
    | crearNodo au => left; simp [Grafo.paso, Grafo.aplicar, OpSuma.delta]; split <;> simp [Delta.nada]
    | relacionar au t o d => left; simp [Grafo.paso, Grafo.aplicar, OpSuma.delta]; split <;> simp [Delta.nada]
    | decir au s p t => left; simp [Grafo.paso, Grafo.aplicar, OpSuma.delta]; split <;> simp [Delta.nada]
    | retirar au s => left; simp [Grafo.paso, Grafo.aplicar, OpSuma.delta]; split <;> simp [Delta.nada]
    | notarCambio au n hu => left; exact (notarCambio_solo_observa g au n hu).2.2.1
    | aceptar au h => left; simp [Grafo.paso, Grafo.aplicar, OpSuma.delta]; split <;> simp [Delta.nada]
    | actuar regla ef s t =>
      left; simp only [Grafo.paso, Grafo.aplicar, OpSuma.delta]
      split
      · simp [Delta.nada]
      · split <;> simp [Delta.nada]
  | descartar h => exact Or.inl rfl
  | limpiarCalculados => exact Or.inl rfl
  | recalcular c => exact Or.inl rfl

/-- Anclar de nuevo no crea un nodo: es el mismo, con un ancla más, y queda declarado por
    quién y por qué. -/
theorem reanclar_mismo_nodo (g : Grafo) (au : Autor) (n : Ident) (donde contenido : String)
    (hu : Nat) (regla motivo : String) (hn : n ∈ g.nodos) (hau : au.esCalculo = false) :
    let g' := g.paso (.suma (.reanclar au n donde contenido hu regla motivo))
    g'.nodos = g.nodos ∧
    g'.anclaVigente n = some ⟨n, donde, contenido, hu, regla, g.reloj⟩ ∧
    (⟨.nodo n, au, .declarado, g.reloj, .reanclado motivo⟩ : Hecho) ∈ g'.hechos := by
  simp [Grafo.paso, Grafo.aplicar, OpSuma.delta, hn, hau, Grafo.anclaVigente]

end SldbSpec
