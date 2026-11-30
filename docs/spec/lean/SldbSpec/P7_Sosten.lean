/-
  Principio 7, segunda parte: saber algo es poder sostenerlo.

  "Un hecho vale mientras se mantiene aquello en que se apoya. Cuando un apoyo se mueve, la
  consecuencia baja por las relaciones y no se lo lleva todo."
  (`docs/spec/principios/fundamentos.md`, principio 7)

  README, "Cuando el afuera se mueve": "la mayor parte del grafo no tiene ningún camino desde
  la función y no se entera".

  El tipo de relación "se apoya en" es un nodo que el núcleo no nombra: aquí es un parámetro
  (`apoyo`).
-/
import SldbSpec.Operaciones

namespace SldbSpec

/-- `n` se apoya directamente en `m`. -/
def seApoya (rels : List Relacion) (apoyo n m : Ident) : Prop :=
  ∃ r ∈ rels, r.tipo = apoyo ∧ r.origen = n ∧ r.destino = m

/-- `n` alcanza a `m` siguiendo apoyos, en cero o más pasos. -/
inductive Alcanza (rels : List Relacion) (apoyo : Ident) : Ident → Ident → Prop where
  | aqui (n : Ident) : Alcanza rels apoyo n n
  | paso {n m k : Ident} : seApoya rels apoyo n m → Alcanza rels apoyo m k →
      Alcanza rels apoyo n k

/-- Un nodo anclado está movido si se observó un cambio afuera posterior a todas sus anclas.
    Volver a anclar lo deja firme otra vez. -/
def movido (hechos : List Hecho) (anclas : List Ancla) (a : Ident) : Prop :=
  ∃ h ∈ hechos, h.sujeto = .nodo a ∧ h.como = .observado ∧ (∃ hu, h.dice = .cambioAfuera hu) ∧
    ∀ an ∈ anclas, an.nodo = a → an.cuando < h.cuando

/-- Un nodo está en duda si alcanza, por apoyos, a un nodo movido. -/
def Grafo.enDuda (g : Grafo) (apoyo n : Ident) : Prop :=
  ∃ a, Alcanza g.relaciones apoyo n a ∧ movido g.hechos g.anclas a

/-! ## La consecuencia baja por las relaciones -/

/-- Si se nota un cambio en `a`, posterior a sus anclas, todo lo que alcanza a `a` queda en
    duda. -/
theorem cambio_baja (g : Grafo) (apoyo a n : Ident) (au : Autor) (hu t : Nat)
    (hn : Alcanza g.relaciones apoyo n a)
    (ht : ∀ an ∈ g.anclas, an.nodo = a → an.cuando < t) :
    (g.notarCambio a au hu t).enDuda apoyo n := by
  refine ⟨a, hn, ?_⟩
  refine ⟨{ sujeto := .nodo a, autor := au, como := .observado, cuando := t,
            dice := .cambioAfuera hu }, ?_, rfl, rfl, ⟨hu, rfl⟩, ht⟩
  simp [Grafo.notarCambio, Grafo.decir]

/-! ## Y no se lo lleva todo -/

/-- Lo que ya estaba en duda sigue en duda: notar un cambio no arregla nada. -/
theorem cambio_no_arregla (g : Grafo) (apoyo a n : Ident) (au : Autor) (hu t : Nat)
    (h : g.enDuda apoyo n) : (g.notarCambio a au hu t).enDuda apoyo n := by
  obtain ⟨x, hx, f, hf, r1, r2, r3, r4⟩ := h
  refine ⟨x, hx, f, ?_, r1, r2, r3, r4⟩
  simp [Grafo.notarCambio, Grafo.decir, hf]

/-- Localidad: un nodo que no alcanza a `a` no cambia de estado cuando `a` cambia. -/
theorem cambio_es_local (g : Grafo) (apoyo a n : Ident) (au : Autor) (hu t : Nat)
    (hno : ¬ Alcanza g.relaciones apoyo n a) :
    (g.notarCambio a au hu t).enDuda apoyo n ↔ g.enDuda apoyo n := by
  constructor
  · intro h
    obtain ⟨x, hx, f, hf, r1, r2, r3, r4⟩ := h
    simp [Grafo.notarCambio, Grafo.decir] at hf
    rcases hf with rfl | hf
    · -- el hecho nuevo habla de `a`: entonces `x = a`, y `n` alcanzaría a `a`
      simp at r1
      subst r1
      exact absurd hx hno
    · exact ⟨x, hx, f, hf, r1, r2, r3, r4⟩
  · exact cambio_no_arregla g apoyo a n au hu t

/-! ## El estado no depende de lo calculado -/

/-- Estar en duda sale de lo observado y de las relaciones. Limpiar lo calculado no lo
    cambia: la certeza se puede rehacer. -/
theorem enDuda_sin_calculados (g : Grafo) (apoyo n : Ident) :
    g.limpiarCalculados.enDuda apoyo n ↔ g.enDuda apoyo n := by
  constructor
  · intro h
    obtain ⟨x, hx, f, hf, r1, r2, r3, r4⟩ := h
    simp [Grafo.limpiarCalculados, Grafo.noCalculados, List.mem_filter] at hf
    exact ⟨x, hx, f, hf.1, r1, r2, r3, r4⟩
  · intro h
    obtain ⟨x, hx, f, hf, r1, r2, r3, r4⟩ := h
    refine ⟨x, hx, f, ?_, r1, r2, r3, r4⟩
    simp [Grafo.limpiarCalculados, Grafo.noCalculados, List.mem_filter, hf, r2]

/-! ## Volver a anclar deja firme -/

/-- Después de anclar de nuevo, con fecha posterior a todo cambio observado, el nodo deja de
    estar movido. "Eso lo ve quien revisa, y lo resuelve anclando de nuevo; queda quién lo
    hizo." -/
theorem reanclar_deja_firme (g : Grafo) (a : Ident) (au : Autor) (d : String) (hu : Nat)
    (r : String) (t : Nat)
    (ht : ∀ h ∈ g.hechos, h.sujeto = .nodo a → h.cuando ≤ t) :
    ¬ movido (g.reanclar a au d hu r t).hechos (g.reanclar a au d hu r t).anclas a := by
  intro h
  obtain ⟨f, hf, r1, r2, r3, r4⟩ := h
  have hlt := r4 { nodo := a, donde := d, huella := hu, regla := r, cuando := t }
    (by simp [Grafo.reanclar]) rfl
  simp [Grafo.reanclar] at hf
  rcases hf with rfl | hf
  · simp at r2
  · have := ht f hf r1
    simp at hlt
    exact absurd hlt (Nat.not_lt.mpr this)

/-!
## Abierto

El spec dice que "la certeza tiene grados y zonas" y que algo "puede sostenerse por otro lado".
JP, 2026-11-27: "definir el mínimo viable". La propuesta está en
`docs/spec/mecanismos/cambio-y-certeza.md` (firme, movido, suelto) y no está aprobada.

Aquí se define solo lo que no depende de esa decisión: estar o no en duda. Quedan sin
traducir, a la espera:

- qué estado tiene un nodo en duda que conserva otro apoyo que no está en duda;
- qué pasa si los apoyos forman un ciclo (`Alcanza` lo admite; el spec no lo dice);
- si un cambio de huella que no cambia el sentido (reformatear) pone en duda
  (`docs/spec/principios/criterios.md`, "Casos que estos criterios no deciden").
-/

/-- Tiene otro apoyo: se apoya directamente en algo que no está en duda. Es la definición
    que necesitaría "sostenerse por otro lado"; no hay teorema sobre ella todavía. -/
def Grafo.tieneApoyoFirme (g : Grafo) (apoyo n : Ident) : Prop :=
  ∃ m, seApoya g.relaciones apoyo n m ∧ ¬ g.enDuda apoyo m

end SldbSpec
