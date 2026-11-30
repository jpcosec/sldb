/-
  Cuándo dos grafos son el mismo salvo renombrar.

  Un motor real no usa las identidades 0, 1, 2…, tiene otro reloj y no guarda listas en orden
  de inserción. Para comparar un motor con el modelo hace falta decir cuándo dos grafos son el
  mismo salvo eso (JP, sobre comparar un motor con el modelo salvo renombrar: "por eso lean es
  buena idea").

  Dos grafos son equivalentes si hay:
  - una correspondencia entre identidades (`f`), que no junta dos identidades usadas;
  - una correspondencia entre instantes (`τ`), que conserva el orden de los hechos que no son
    calculados;
  - y, con eso, los mismos nodos, las mismas relaciones y los mismos hechos, vistos como
    conjuntos: no importa el orden ni cuántas veces está cada uno.

  No se comparan `siguiente` ni `reloj`. La fecha de un hecho calculado tampoco: no se le cree
  (`Basico.lean`, `Grafo.Bien.hechos_antes`). Las cargas y los textos pasan sin cambio: si una
  carga guardara una identidad adentro, no se renombraría.

  Aquí se prueba qué se conserva por la equivalencia y qué no.
-/
import SldbSpec.Pasos
import SldbSpec.P1_Relaciones
import SldbSpec.P6_Autoria

namespace SldbSpec

/-- Renombrar un sujeto. -/
def Sujeto.ren (f : Ident → Ident) : Sujeto → Sujeto
  | .nodo i => .nodo (f i)
  | .relacion i => .relacion (f i)

/-- Renombrar una relación: su identidad, su tipo y sus dos extremos. -/
def Relacion.ren (f : Ident → Ident) (r : Relacion) : Relacion :=
  ⟨f r.ident, f r.tipo, f r.origen, f r.destino⟩

/-- `h'` es `h` salvo renombrar: el mismo autor, el mismo modo y el mismo dicho, sobre el
    sujeto renombrado y en el instante que corresponde. La fecha de lo calculado no se mira. -/
structure Hecho.Corresponde (f : Ident → Ident) (τ : Nat → Nat) (h h' : Hecho) : Prop where
  sujeto : h'.sujeto = h.sujeto.ren f
  autor : h'.autor = h.autor
  como : h'.como = h.como
  dice : h'.dice = h.dice
  cuando : h.como ≠ .calculado → h'.cuando = τ h.cuando

/-- Una identidad usada: la de un nodo o la de una relación. -/
def Grafo.usa (g : Grafo) (i : Ident) : Prop :=
  i ∈ g.nodos ∨ ∃ r ∈ g.relaciones, r.ident = i

/-- `g'` es `g` salvo renombrar identidades con `f`, cambiar de reloj con `τ`, y el orden y
    las repeticiones de las colecciones. -/
structure Grafo.Equiv (f : Ident → Ident) (τ : Nat → Nat) (g g' : Grafo) : Prop where
  /-- La correspondencia no junta dos identidades usadas. -/
  inyectiva : ∀ i j, g.usa i → g.usa j → f i = f j → i = j
  /-- El reloj conserva el orden de los hechos que no son calculados. -/
  orden : ∀ h ∈ g.hechos, ∀ k ∈ g.hechos, h.como ≠ .calculado → k.como ≠ .calculado →
    (h.cuando < k.cuando ↔ τ h.cuando < τ k.cuando)
  nodos_ida : ∀ i ∈ g.nodos, f i ∈ g'.nodos
  nodos_vuelta : ∀ j ∈ g'.nodos, ∃ i ∈ g.nodos, f i = j
  rels_ida : ∀ r ∈ g.relaciones, r.ren f ∈ g'.relaciones
  rels_vuelta : ∀ r' ∈ g'.relaciones, ∃ r ∈ g.relaciones, r.ren f = r'
  hechos_ida : ∀ h ∈ g.hechos, ∃ h' ∈ g'.hechos, h.Corresponde f τ h'
  hechos_vuelta : ∀ h' ∈ g'.hechos, ∃ h ∈ g.hechos, h.Corresponde f τ h'

/-- El mismo contenido: equivalentes sin renombrar nada. Solo cambian el orden, las
    repeticiones y los contadores. -/
abbrev Grafo.MismoContenido (g g' : Grafo) : Prop := Grafo.Equiv id id g g'

theorem Sujeto.ren_id (s : Sujeto) : s.ren id = s := by cases s <;> rfl

theorem Relacion.ren_id (r : Relacion) : r.ren id = r := rfl

theorem Hecho.corresponde_id (h : Hecho) : h.Corresponde id id h :=
  ⟨(Sujeto.ren_id _).symm, rfl, rfl, rfl, fun _ => rfl⟩

/-- Todo grafo es equivalente a sí mismo. -/
theorem Grafo.Equiv.refl (g : Grafo) : g.MismoContenido g :=
  { inyectiva := fun _ _ _ _ e => e
    orden := fun _ _ _ _ _ _ => Iff.rfl
    nodos_ida := fun _ hi => hi
    nodos_vuelta := fun j hj => ⟨j, hj, rfl⟩
    rels_ida := fun _ hr => hr
    rels_vuelta := fun r hr => ⟨r, hr, rfl⟩
    hechos_ida := fun h hh => ⟨h, hh, h.corresponde_id⟩
    hechos_vuelta := fun h hh => ⟨h, hh, h.corresponde_id⟩ }

/-- Dos grafos que solo difieren en los contadores tienen el mismo contenido. -/
theorem Grafo.mismoContenido_de_campos (g g' : Grafo) (hn : g'.nodos = g.nodos)
    (hr : g'.relaciones = g.relaciones) (hh : g'.hechos = g.hechos) : g.MismoContenido g' := by
  have e := Grafo.Equiv.refl g
  exact
    { inyectiva := e.inyectiva
      orden := e.orden
      nodos_ida := by rw [hn]; exact e.nodos_ida
      nodos_vuelta := by rw [hn]; exact e.nodos_vuelta
      rels_ida := by rw [hr]; exact e.rels_ida
      rels_vuelta := by rw [hr]; exact e.rels_vuelta
      hechos_ida := by rw [hh]; exact e.hechos_ida
      hechos_vuelta := by rw [hh]; exact e.hechos_vuelta }

/-! ## Lo que la equivalencia conserva -/

variable {f : Ident → Ident} {τ : Nat → Nat} {g g' : Grafo}

/-- Existir se conserva. -/
theorem Grafo.Equiv.existe (e : Grafo.Equiv f τ g g') (s : Sujeto) (hs : g.existe s) :
    g'.existe (s.ren f) := by
  cases s with
  | nodo i => exact e.nodos_ida i hs
  | relacion i =>
    obtain ⟨r, hr, rfl⟩ := hs
    exact ⟨r.ren f, e.rels_ida r hr, rfl⟩

/-- La estructura de un grafo bien formado se conserva: los extremos de toda relación son
    nodos, todo hecho habla de algo que existe y una identidad nombra una sola relación. -/
theorem Grafo.Equiv.estructura (e : Grafo.Equiv f τ g g') (b : g.Estructura) :
    g'.Estructura := by
  refine ⟨?_, ?_, ?_⟩
  · intro r' hr'
    obtain ⟨r, hr, rfl⟩ := e.rels_vuelta r' hr'
    have ⟨a, c, t⟩ := b.extremos r hr
    exact ⟨e.nodos_ida _ a, e.nodos_ida _ c, e.nodos_ida _ t⟩
  · intro h' hh'
    obtain ⟨h, hh, c⟩ := e.hechos_vuelta h' hh'
    rw [c.sujeto]
    exact e.existe _ (b.hechos_de_algo h hh)
  · intro r1' h1 r2' h2 ei
    obtain ⟨r1, hr1, rfl⟩ := e.rels_vuelta r1' h1
    obtain ⟨r2, hr2, rfl⟩ := e.rels_vuelta r2' h2
    have : r1.ident = r2.ident :=
      e.inyectiva _ _ (Or.inr ⟨r1, hr1, rfl⟩) (Or.inr ⟨r2, hr2, rfl⟩) ei
    rw [b.rels_una r1 hr1 r2 hr2 this]

/-- La autoría se conserva: ninguna declaración firmada por un cálculo. -/
theorem Grafo.Equiv.autoria (e : Grafo.Equiv f τ g g') (a : g.autoriaBien) :
    g'.autoriaBien := by
  intro h' hh' hd
  obtain ⟨h, hh, c⟩ := e.hechos_vuelta h' hh'
  rw [c.autor]
  exact a h hh (by rw [← c.como]; exact hd)

/-- Que lo calculado lo firma un cálculo se conserva. -/
theorem Grafo.Equiv.calculo (e : Grafo.Equiv f τ g g') (a : g.calculoBien) :
    g'.calculoBien := by
  intro h' hh' hd
  obtain ⟨h, hh, c⟩ := e.hechos_vuelta h' hh'
  rw [c.autor]
  exact a h hh (by rw [← c.como]; exact hd)

/-- Que toda relación tiene quién la declaró se conserva. -/
theorem Grafo.Equiv.relsDeclaradas (e : Grafo.Equiv f τ g g') (d : g.relsDeclaradas) :
    g'.relsDeclaradas := by
  intro r' hr'
  obtain ⟨r, hr, rfl⟩ := e.rels_vuelta r' hr'
  obtain ⟨h, hh, s1, s2, s3⟩ := d r hr
  obtain ⟨h', hh', c⟩ := e.hechos_ida h hh
  exact ⟨h', hh', by rw [c.sujeto, s1]; rfl, by rw [c.como, s2], by rw [c.dice, s3]⟩

/-- Un hecho que no es calculado tiene un solo correspondiente. -/
theorem Hecho.Corresponde.unico {h h1 h2 : Hecho} (c1 : h.Corresponde f τ h1)
    (c2 : h.Corresponde f τ h2) (hnc : h.como ≠ .calculado) : h1 = h2 := by
  cases h1; cases h2
  have a := c1.sujeto; have b := c2.sujeto
  have a2 := c1.autor; have b2 := c2.autor
  have a3 := c1.como; have b3 := c2.como
  have a4 := c1.dice; have b4 := c2.dice
  have a5 := c1.cuando hnc; have b5 := c2.cuando hnc
  simp only at a b a2 b2 a3 b3 a4 b4 a5 b5
  simp [a, b, a2, b2, a3, b3, a4, b4, a5, b5]

/-- "Nada firme se pierde" se conserva. Si de `g1` a `g2` no se perdió ningún hecho observado
    o declarado, y `g1'` y `g2'` son esos dos grafos salvo renombrar con la misma
    correspondencia, de `g1'` a `g2'` tampoco se perdió ninguno. -/
theorem Grafo.Equiv.firmes {g1 g2 g1' g2' : Grafo} (e1 : Grafo.Equiv f τ g1 g1')
    (e2 : Grafo.Equiv f τ g2 g2')
    (hf : ∀ h ∈ g1.hechos, h.firme = true → h ∈ g2.hechos) :
    ∀ h' ∈ g1'.hechos, h'.firme = true → h' ∈ g2'.hechos := by
  intro h' hh' hfi
  obtain ⟨h, hh, c⟩ := e1.hechos_vuelta h' hh'
  have hfi' : h.firme = true := by simpa [Hecho.firme, c.como] using hfi
  obtain ⟨h'', hh'', c'⟩ := e2.hechos_ida h (hf h hh hfi')
  have hnc : h.como ≠ .calculado := by simpa using firme_no_calculado h hfi'
  rw [c.unico c' hnc]
  exact hh''

/-- Estar retirado se conserva. -/
theorem Grafo.Equiv.retirado (e : Grafo.Equiv f τ g g') (s : Sujeto) (hr : g.retirado s) :
    g'.retirado (s.ren f) := by
  obtain ⟨h, hh, s1, s2, s3⟩ := hr
  obtain ⟨h', hh', c⟩ := e.hechos_ida h hh
  exact ⟨h', hh', by rw [c.sujeto, s1], by rw [c.dice, s2], by rw [c.como, s3]⟩

/-! ## Lo que la equivalencia no conserva

Lo que habla de contadores (`nodos_usados`, `rels_usadas`, `hechos_antes`), del orden de las
listas ("lo más nuevo adelante") y de repeticiones (`nodos_unicos`, `rels_unicas` como lista
sin repetidos). Por eso `Grafo.Bien` entero no se conserva, y sí `Grafo.Estructura`. -/

/-- Un grafo bien formado y otro con el mismo contenido que no lo está: basta mover el
    contador de identidades. -/
theorem bien_no_se_conserva :
    ∃ g g' : Grafo, g.MismoContenido g' ∧ g.Bien ∧ ¬ g'.Bien := by
  refine ⟨⟨[0], [], [], 1, 0⟩, ⟨[0], [], [], 0, 0⟩,
    Grafo.mismoContenido_de_campos _ _ rfl rfl rfl, ?_, ?_⟩
  · refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> simp
  · intro b
    exact absurd (b.nodos_usados 0 (by simp)) (by simp)

/-- Tampoco se conserva "sin repetidos": el mismo nodo dos veces en la lista es el mismo
    conjunto de nodos. -/
theorem sin_repetidos_no_se_conserva :
    ∃ g g' : Grafo, g.MismoContenido g' ∧ g.nodos.Nodup ∧ ¬ g'.nodos.Nodup := by
  refine ⟨⟨[0], [], [], 1, 0⟩, ⟨[0, 0], [], [], 1, 0⟩, ?_, by simp, by simp⟩
  have e := Grafo.Equiv.refl (⟨[0], [], [], 1, 0⟩ : Grafo)
  exact
    { inyectiva := fun _ _ _ _ x => x
      orden := e.orden
      nodos_ida := fun i hi => by simp at hi ⊢; exact hi
      nodos_vuelta := fun j hj => ⟨j, by simpa using hj, rfl⟩
      rels_ida := e.rels_ida
      rels_vuelta := e.rels_vuelta
      hechos_ida := e.hechos_ida
      hechos_vuelta := e.hechos_vuelta }

end SldbSpec
