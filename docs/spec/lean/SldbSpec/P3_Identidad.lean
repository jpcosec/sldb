/-
  Principio 3: hay un adentro y un afuera, y el afuera perturba pero no instruye.

  "Adentro hay una red con topología propia, y solo ella tiene identidad."
  (`docs/spec/principios/fundamentos.md`, principio 3)

  estructuras.md, "Nodo": la identidad es "estable, única dentro de su store, nunca
  reutilizada. No depende de su contenido, de su nombre ni de dónde está algo afuera".
-/
import SldbSpec.Operaciones

namespace SldbSpec

/-! ## La identidad no se reutiliza -/

/-- La identidad que da `crearNodo` no estaba usada. -/
theorem crearNodo_nueva (g : Grafo) (b : g.Bien) : (g.crearNodo).2 ∉ g.nodos := by
  intro h
  have := b.nodos_usados _ h
  simp [Grafo.crearNodo] at this

/-- La identidad que da `anclar` no estaba usada. -/
theorem anclar_nueva (g : Grafo) (b : g.Bien) (au : Autor) (d : String) (hu : Nat)
    (r : String) (t : Nat) : (g.anclar au d hu r t).2 ∉ g.nodos := by
  intro h
  have := b.nodos_usados _ h
  simp [Grafo.anclar] at this

/-- Ninguna operación devuelve una identidad libre: `siguiente` nunca retrocede. -/
theorem siguiente_no_retrocede (g : Grafo) (au : Autor) (d : String) (hu : Nat) (r : String)
    (t : Nat) (h : Hecho) (s : Sujeto) (c : Calculo) (ti o de n : Ident) :
    g.siguiente ≤ (g.crearNodo).1.siguiente ∧
    g.siguiente ≤ (g.anclar au d hu r t).1.siguiente ∧
    g.siguiente ≤ (g.relacionar ti o de).1.siguiente ∧
    g.siguiente ≤ (g.decir h).siguiente ∧
    g.siguiente ≤ (g.retirar s au t).siguiente ∧
    g.siguiente ≤ (g.notarCambio n au hu t).siguiente ∧
    g.siguiente ≤ (g.reanclar n au d hu r t).siguiente ∧
    g.siguiente ≤ g.limpiarCalculados.siguiente ∧
    g.siguiente ≤ (g.recalcular c).siguiente := by
  simp [Grafo.crearNodo, Grafo.anclar, Grafo.relacionar, Grafo.decir, Grafo.retirar,
    Grafo.notarCambio, Grafo.reanclar, Grafo.limpiarCalculados, Grafo.recalcular]

/-! ## Un nodo es ese nodo y lo sigue siendo -/

/-- Ninguna operación quita un nodo. Lo que pase afuera (`notarCambio`), retirar o volver a
    anclar dejan el nodo donde estaba, con su misma identidad. -/
theorem nodos_permanecen (g : Grafo) (au : Autor) (d : String) (hu : Nat) (r : String)
    (t : Nat) (h : Hecho) (s : Sujeto) (c : Calculo) (ti o de n : Ident) (i : Ident)
    (hi : i ∈ g.nodos) :
    i ∈ (g.crearNodo).1.nodos ∧
    i ∈ (g.anclar au d hu r t).1.nodos ∧
    i ∈ (g.relacionar ti o de).1.nodos ∧
    i ∈ (g.decir h).nodos ∧
    i ∈ (g.retirar s au t).nodos ∧
    i ∈ (g.notarCambio n au hu t).nodos ∧
    i ∈ (g.reanclar n au d hu r t).nodos ∧
    i ∈ g.limpiarCalculados.nodos ∧
    i ∈ (g.recalcular c).nodos := by
  simp [Grafo.crearNodo, Grafo.anclar, Grafo.relacionar, Grafo.decir, Grafo.retirar,
    Grafo.notarCambio, Grafo.reanclar, Grafo.limpiarCalculados, Grafo.recalcular, hi]

/-! ## Anclar crea un nodo y nada más -/

/-- JP, 2026-11-27: "un anclaje crea solo un nodo". -/
theorem anclar_un_nodo (g : Grafo) (au : Autor) (d : String) (hu : Nat) (r : String)
    (t : Nat) :
    (g.anclar au d hu r t).1.nodos.length = g.nodos.length + 1 ∧
    (g.anclar au d hu r t).1.relaciones = g.relaciones := by
  simp [Grafo.anclar]

/-! ## El afuera perturba pero no instruye -/

/-- Notar un cambio afuera no toca nodos, relaciones ni anclas: solo agrega un hecho. Qué se
    sigue de eso lo decide la red (principio 7), no el archivo. -/
theorem notarCambio_solo_agrega (g : Grafo) (n : Ident) (au : Autor) (hu t : Nat) :
    (g.notarCambio n au hu t).nodos = g.nodos ∧
    (g.notarCambio n au hu t).relaciones = g.relaciones ∧
    (g.notarCambio n au hu t).anclas = g.anclas ∧
    ∃ h, (g.notarCambio n au hu t).hechos = h :: g.hechos ∧ h.como = .observado := by
  simp [Grafo.notarCambio, Grafo.decir]

/-- No hay reconexión sola: notar un cambio no agrega anclas. Un ancla nueva solo aparece con
    `anclar` o `reanclar`, y `reanclar` deja un hecho declarado con autor
    (JP, 2026-11-27: "la reconexión es consecuencia de un anclaje nuevo"). -/
theorem reanclar_queda_declarado (g : Grafo) (n : Ident) (au : Autor) (d : String) (hu : Nat)
    (r : String) (t : Nat) :
    ∃ h, (g.reanclar n au d hu r t).hechos = h :: g.hechos ∧ h.como = .declarado ∧
      h.autor = au ∧ h.sujeto = .nodo n := by
  simp [Grafo.reanclar]

/-! ## Las operaciones conservan un grafo bien formado -/

theorem crearNodo_bien (g : Grafo) (b : g.Bien) : (g.crearNodo).1.Bien := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro i hi
    simp [Grafo.crearNodo] at hi ⊢
    rcases hi with rfl | hi
    · exact Nat.lt_succ_self _
    · have := b.nodos_usados i hi; exact Nat.lt_succ_of_lt this
  · intro r hr
    simp [Grafo.crearNodo] at hr ⊢
    have := b.rels_usadas r hr; exact Nat.lt_succ_of_lt this
  · intro r hr
    simp [Grafo.crearNodo] at hr ⊢
    have ⟨a, c, d⟩ := b.extremos r hr
    exact ⟨Or.inr a, Or.inr c, Or.inr d⟩
  · intro a ha
    simp [Grafo.crearNodo] at ha ⊢
    exact Or.inr (b.anclas_en_nodos a ha)

theorem anclar_bien (g : Grafo) (b : g.Bien) (au : Autor) (d : String) (hu : Nat)
    (r : String) (t : Nat) : (g.anclar au d hu r t).1.Bien := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro i hi
    simp [Grafo.anclar] at hi ⊢
    rcases hi with rfl | hi
    · exact Nat.lt_succ_self _
    · have := b.nodos_usados i hi; exact Nat.lt_succ_of_lt this
  · intro x hx
    simp [Grafo.anclar] at hx ⊢
    have := b.rels_usadas x hx; exact Nat.lt_succ_of_lt this
  · intro x hx
    simp [Grafo.anclar] at hx ⊢
    have ⟨a, c, e⟩ := b.extremos x hx
    exact ⟨Or.inr a, Or.inr c, Or.inr e⟩
  · intro a ha
    simp [Grafo.anclar] at ha ⊢
    rcases ha with rfl | ha
    · exact Or.inl rfl
    · exact Or.inr (b.anclas_en_nodos a ha)

/-- Relacionar exige que el tipo y los dos extremos sean nodos: una relación no termina en un
    archivo ni en una dirección (estructuras.md, "Relación"; marcado ahí como lectura). -/
theorem relacionar_bien (g : Grafo) (b : g.Bien) (ti o de : Ident)
    (hti : ti ∈ g.nodos) (ho : o ∈ g.nodos) (hde : de ∈ g.nodos) :
    (g.relacionar ti o de).1.Bien := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro i hi
    simp [Grafo.relacionar] at hi ⊢
    have := b.nodos_usados i hi; exact Nat.lt_succ_of_lt this
  · intro x hx
    simp [Grafo.relacionar] at hx ⊢
    rcases hx with rfl | hx
    · exact Nat.lt_succ_self _
    · have := b.rels_usadas x hx; exact Nat.lt_succ_of_lt this
  · intro x hx
    simp [Grafo.relacionar] at hx ⊢
    rcases hx with rfl | hx
    · exact ⟨ho, hde, hti⟩
    · exact b.extremos x hx
  · intro a ha
    simp [Grafo.relacionar] at ha ⊢
    exact b.anclas_en_nodos a ha

end SldbSpec
