/-
  Principio 7, segunda parte: saber algo es poder sostenerlo.

  "Un hecho vale mientras se mantiene aquello en que se apoya. Cuando un apoyo se mueve, la
  consecuencia baja por las relaciones y no se lo lleva todo."
  (`docs/spec/principios/fundamentos.md`, principio 7)

  README, "Cuando el afuera se mueve": "la mayor parte del grafo no tiene ningún camino desde
  la función y no se entera". Y: "si borran la función, queda declarado que ya no está, su
  nodo sigue con ese hecho encima, y la consecuencia baja como cualquier otro cambio".

  El tipo de relación "se apoya en" es un nodo que el núcleo no nombra: aquí es un parámetro
  (`apoyo`).

  Este archivo traduce solo la parte que el spec ya fija: que la consecuencia baja y que es
  local. Lo que el spec deja abierto está al final, y es mucho.
-/
import SldbSpec.Pasos
import SldbSpec.P3_Identidad
import SldbSpec.P7_NadaSeBorra

namespace SldbSpec

/-- `n` se apoya directamente en `m`: hay una relación de apoyo, no retirada, de `n` a `m`. -/
def Grafo.seApoya (g : Grafo) (apoyo n m : Ident) : Prop :=
  ∃ r ∈ g.relaciones, r.tipo = apoyo ∧ r.origen = n ∧ r.destino = m ∧
    ¬ g.retirado (.relacion r.ident)

/-- `n` alcanza a `m` siguiendo apoyos, en cero o más pasos. -/
inductive Grafo.Alcanza (g : Grafo) (apoyo : Ident) : Ident → Ident → Prop where
  | aqui (n : Ident) : Alcanza g apoyo n n
  | paso {n m k : Ident} : g.seApoya apoyo n m → Alcanza g apoyo m k → Alcanza g apoyo n k

/-- Un nodo anclado está movido si se observó un cambio afuera después de su ancla vigente.
    El orden es el del reloj del grafo, no una fecha que ponga quien llama. -/
def Grafo.movido (g : Grafo) (a : Ident) : Prop :=
  ∃ an, g.anclaVigente a = some an ∧
    ∃ h ∈ g.hechos, h.sujeto = .nodo a ∧ h.como = .observado ∧ (∃ hu, h.dice = .cambio hu) ∧
      an.cuando < h.cuando

/-- Un nodo cayó como apoyo si está movido o si se retiró. -/
def Grafo.caido (g : Grafo) (a : Ident) : Prop :=
  g.movido a ∨ g.retirado (.nodo a)

/-- Un nodo está en duda si alcanza, por apoyos, a un nodo caído. -/
def Grafo.enDuda (g : Grafo) (apoyo n : Ident) : Prop :=
  ∃ a, g.Alcanza apoyo n a ∧ g.caido a

/-! ## La consecuencia baja por las relaciones -/

/-- Notar un cambio en un nodo anclado lo deja movido. -/
theorem cambio_mueve (g : Grafo) (b : g.Bien) (au : Autor) (a : Ident) (hu : Option Nat)
    (an : Ancla) (hv : g.anclaVigente a = some an) (ha : a ∈ g.nodos)
    (hdist : hu ≠ some an.huella) :
    (g.paso (.suma (.notarCambio au a hu))).movido a := by
  have han : an ∈ g.anclas := List.mem_of_find?_eq_some hv
  refine ⟨an, ?_, ⟨.nodo a, au, .observado, g.reloj, .cambio hu⟩, ?_, rfl, rfl, ⟨hu, rfl⟩,
    b.anclas_antes an han⟩
  · have := (notarCambio_solo_observa g au a hu).2.2.1
    simp only [Grafo.anclaVigente] at hv ⊢
    rw [this]; exact hv
  · simp [Grafo.paso, Grafo.aplicar, OpSuma.delta, hv, ha, hdist]

/-- Retirar un nodo lo deja caído como apoyo: "la consecuencia baja como cualquier otro
    cambio". -/
theorem retirar_tumba (g : Grafo) (au : Autor) (a : Ident) (ha : a ∈ g.nodos)
    (hau : au.esCalculo = false) : (g.paso (.suma (.retirar au (.nodo a)))).caido a :=
  Or.inr (retirar_se_ve g au (.nodo a) ha hau).2.2

/-- Si un nodo cae, todo lo que lo alcanza queda en duda. -/
theorem caida_baja (g : Grafo) (apoyo n a : Ident) (hn : g.Alcanza apoyo n a)
    (hc : g.caido a) : g.enDuda apoyo n :=
  ⟨a, hn, hc⟩

/-! ## Y no se lo lleva todo -/

/-- Un nodo que no alcanza a ningún nodo caído no está en duda: "la mayor parte del grafo no
    tiene ningún camino desde la función y no se entera". -/
theorem sin_camino_no_duda (g : Grafo) (apoyo n : Ident)
    (h : ∀ a, g.caido a → ¬ g.Alcanza apoyo n a) : ¬ g.enDuda apoyo n := by
  intro ⟨a, hn, hc⟩
  exact h a hc hn

/-- Notar un cambio no altera qué alcanza a qué: los apoyos son los mismos. -/
theorem notarCambio_mismos_apoyos (g : Grafo) (au : Autor) (a : Ident) (hu : Option Nat)
    (apoyo n m : Ident) :
    (g.paso (.suma (.notarCambio au a hu))).seApoya apoyo n m ↔ g.seApoya apoyo n m := by
  have hs := notarCambio_solo_observa g au a hu
  have hret : ∀ s, (g.paso (.suma (.notarCambio au a hu))).retirado s ↔ g.retirado s := by
    intro s
    constructor
    · intro ⟨f, hf, r1, r2, r3⟩
      rcases hs.2.2.2 with e | e
      · rw [e] at hf; exact ⟨f, hf, r1, r2, r3⟩
      · rw [e] at hf
        simp at hf
        rcases hf with rfl | hf
        · simp at r2
        · exact ⟨f, hf, r1, r2, r3⟩
    · exact retirado_permanece g _ s
  simp only [Grafo.seApoya]
  rw [hs.2.1]
  constructor
  · intro ⟨r, hr, a1, a2, a3, a4⟩
    exact ⟨r, hr, a1, a2, a3, fun h => a4 ((hret _).mpr h)⟩
  · intro ⟨r, hr, a1, a2, a3, a4⟩
    exact ⟨r, hr, a1, a2, a3, fun h => a4 ((hret _).mp h)⟩

/-- Notar un cambio no cambia qué está retirado. -/
theorem notarCambio_mismo_retirado (g : Grafo) (au : Autor) (a : Ident) (hu : Option Nat)
    (s : Sujeto) : (g.paso (.suma (.notarCambio au a hu))).retirado s ↔ g.retirado s := by
  have hs := notarCambio_solo_observa g au a hu
  constructor
  · intro ⟨f, hf, r1, r2, r3⟩
    rcases hs.2.2.2 with e | e
    · rw [e] at hf; exact ⟨f, hf, r1, r2, r3⟩
    · rw [e] at hf
      simp at hf
      rcases hf with rfl | hf
      · simp at r2
      · exact ⟨f, hf, r1, r2, r3⟩
  · exact retirado_permanece g _ s

theorem alcanza_congr (g g' : Grafo) (apoyo : Ident)
    (h : ∀ n m, g'.seApoya apoyo n m ↔ g.seApoya apoyo n m) (n k : Ident)
    (ha : g'.Alcanza apoyo n k) : g.Alcanza apoyo n k := by
  induction ha with
  | aqui n => exact .aqui n
  | paso hs _ ih => exact .paso ((h _ _).mp hs) ih

/-- Localidad: cuando cambia `a`, un nodo que no alcanza a `a` no entra en duda por eso. Si
    queda en duda, es que ya lo estaba. -/
theorem cambio_es_local (g : Grafo) (au : Autor) (a : Ident) (hu : Option Nat)
    (apoyo n : Ident) (hno : ¬ g.Alcanza apoyo n a)
    (hd : (g.paso (.suma (.notarCambio au a hu))).enDuda apoyo n) : g.enDuda apoyo n := by
  obtain ⟨x, hx, hc⟩ := hd
  have hx' := alcanza_congr g _ apoyo (notarCambio_mismos_apoyos g au a hu apoyo) n x hx
  refine ⟨x, hx', ?_⟩
  have hs := notarCambio_solo_observa g au a hu
  rcases hc with ⟨an, hv, f, hf, r1, r2, r3, r4⟩ | hr
  · left
    have hv' : g.anclaVigente x = some an := by
      simp only [Grafo.anclaVigente] at hv ⊢
      rw [hs.2.2.1] at hv; exact hv
    rcases hs.2.2.2 with e | e
    · rw [e] at hf; exact ⟨an, hv', f, hf, r1, r2, r3, r4⟩
    · rw [e] at hf
      simp at hf
      rcases hf with rfl | hf
      · simp at r1
        subst r1
        exact absurd hx' hno
      · exact ⟨an, hv', f, hf, r1, r2, r3, r4⟩
  · right
    exact (notarCambio_mismo_retirado g au a hu _).mp hr

/-- Notar un cambio no arregla nada: lo que estaba en duda sigue en duda. -/
theorem cambio_no_arregla (g : Grafo) (au : Autor) (a : Ident) (hu : Option Nat)
    (apoyo n : Ident) (hd : g.enDuda apoyo n) :
    (g.paso (.suma (.notarCambio au a hu))).enDuda apoyo n := by
  obtain ⟨x, hx, hc⟩ := hd
  have hs := notarCambio_solo_observa g au a hu
  have hx' : (g.paso (.suma (.notarCambio au a hu))).Alcanza apoyo n x :=
    alcanza_congr _ g apoyo
      (fun n m => (notarCambio_mismos_apoyos g au a hu apoyo n m).symm) n x hx
  refine ⟨x, hx', ?_⟩
  rcases hc with ⟨an, hv, f, hf, r1, r2, r3, r4⟩ | hr
  · left
    refine ⟨an, ?_, f, ?_, r1, r2, r3, r4⟩
    · simp only [Grafo.anclaVigente] at hv ⊢
      rw [hs.2.2.1]; exact hv
    · rcases hs.2.2.2 with e | e <;> rw [e]
      · exact hf
      · exact List.mem_cons_of_mem _ hf
  · right
    exact (notarCambio_mismo_retirado g au a hu _).mpr hr

/-! ## El estado no depende de lo calculado -/

/-- Limpiar lo calculado no cambia qué está retirado. -/
theorem limpiar_mismo_retirado (g : Grafo) (s : Sujeto) :
    (g.paso .limpiarCalculados).retirado s ↔ g.retirado s := by
  constructor
  · intro ⟨f, hf, r1, r2, r3⟩
    simp [Grafo.paso, Grafo.limpio, Grafo.noCalculados, List.mem_filter] at hf
    exact ⟨f, hf.1, r1, r2, r3⟩
  · exact retirado_permanece g _ s

/-- Limpiar lo calculado no cambia qué está movido: la certeza sale de lo observado y de las
    relaciones, y por eso se puede rehacer. -/
theorem limpiar_mismo_movido (g : Grafo) (a : Ident) :
    (g.paso .limpiarCalculados).movido a ↔ g.movido a := by
  constructor
  · intro ⟨an, hv, f, hf, r1, r2, r3, r4⟩
    simp [Grafo.paso, Grafo.limpio, Grafo.noCalculados, List.mem_filter] at hf
    exact ⟨an, hv, f, hf.1, r1, r2, r3, r4⟩
  · intro ⟨an, hv, f, hf, r1, r2, r3, r4⟩
    refine ⟨an, hv, f, ?_, r1, r2, r3, r4⟩
    simp [Grafo.paso, Grafo.limpio, Grafo.noCalculados, List.mem_filter, hf, r2]

/-! ## Volver a anclar -/

/-- Anclar de nuevo un nodo lo deja sin mover: su ancla vigente pasa a ser posterior a todo
    cambio que se haya observado.

    DECISIÓN PENDIENTE (concilio, etapa 1): esto dice que el nodo anclado deja de estar
    movido. No dice que quienes se apoyaban en él queden firmes sin que nadie los revise.
    El README dice que la duda "la ve quien revisa, y lo resuelve anclando de nuevo". Con
    `enDuda` como está definido, volver a anclar la función también saca de la duda al
    párrafo. Falta decidir si cada dependiente necesita su propia revisión. -/
theorem reanclar_no_movido (g : Grafo) (b : g.Bien) (au : Autor) (a : Ident)
    (donde contenido : String) (hu : Nat) (regla motivo : String) (ha : a ∈ g.nodos)
    (hau : au.esCalculo = false) :
    ¬ (g.paso (.suma (.reanclar au a donde contenido hu regla motivo))).movido a := by
  intro ⟨an, hv, f, hf, _, r2, _, r4⟩
  have hnew := (reanclar_mismo_nodo g au a donde contenido hu regla motivo ha hau).2.1
  rw [hnew] at hv
  cases hv
  simp [Grafo.paso, Grafo.aplicar, OpSuma.delta, ha, hau] at hf
  rcases hf with rfl | rfl | hf
  · exact absurd r4 (Nat.lt_irrefl _)
  · exact absurd r4 (Nat.lt_irrefl _)
  · exact absurd r4 (Nat.lt_asymm (b.hechos_antes f hf (by rw [r2]; simp)))

/-!
## Abierto

El spec dice que "la certeza tiene grados y zonas", que algo "puede sostenerse por otro lado"
y que "dos apoyos solo cuentan como dos si son independientes". JP, 2026-11-27: "definir el
mínimo viable". La propuesta está en `docs/spec/mecanismos/cambio-y-certeza.md` (firme,
movido, suelto) y no está aprobada.

Aquí "en duda" es existencial: basta alcanzar un apoyo caído. Eso es más duro que el spec.
Un nodo con un apoyo caído y otro firme queda en duda, y el spec dice que no se cae del todo.
No se tradujo, a la espera de decisión:

- qué estado tiene un nodo que conserva otro apoyo firme, y cuándo dos apoyos son
  independientes;
- si la duda es del nodo o de cada hecho (estructuras.md pone "en qué se apoya" en el hecho);
- si anclar de nuevo un apoyo limpia a quienes dependían de él (ver `reanclar_no_movido`);
- qué pasa con un ciclo de apoyos sin nada firme afuera;
- si un cambio de huella que no cambia el sentido pone en duda. La respuesta natural es que
  lo decide la regla de lectura del ancla: si la regla normaliza el formato, la huella no
  cambia y no hay hecho (`misma_huella_no_es_cambio`);
- medir cuánta certeza y cuánto desorden tiene una zona;
- **retirar el último apoyo saca de la duda** (concilio, segunda vuelta). Si un párrafo solo
  alcanza una función caída por una relación de apoyo, y esa relación se retira, el párrafo
  deja de tener camino a algo caído y `enDuda` dice que no está en duda. Es correcto para "en
  duda" y es justo el caso en que el párrafo quedó sin ningún respaldo. Lo resuelven los
  estados (firme, movido, suelto, sin apoyos), que están propuestos en el contrato del módulo
  Sostén y no aprobados.
-/

/-- Tiene otro apoyo: se apoya directamente en algo que no está en duda. Es la definición
    que necesitaría "sostenerse por otro lado"; no hay teorema sobre ella todavía. -/
def Grafo.tieneApoyoFirme (g : Grafo) (apoyo n : Ident) : Prop :=
  ∃ m, g.seApoya apoyo n m ∧ ¬ g.enDuda apoyo m

end SldbSpec
