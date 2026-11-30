/-
  Contrato del módulo Sostén.

  `docs/spec/mecanismos/modulos.md`: "Baja un cambio por las relaciones que lo llevan y dice
  qué quedó firme, movido o suelto. Entrega: qué depende de qué; el estado de un nodo o de una
  zona. No arregla nada. No decide si algo es cierto." Depende de Grafo, Consulta y Anclaje.
  Principio 7.

  Este archivo tiene tres cosas.

  0. Lo que el spec ya fija (antes en `P7_Sosten.lean`): qué es apoyarse (`seApoya`), alcanzar
     (`Alcanza`), caer (`caido`) y estar en duda (`enDuda`); que la consecuencia baja por las
     relaciones y que un cambio es local.
  1. Los estados firme, movido, suelto y sin apoyos. Son una PROPUESTA: salen de
     `docs/spec/mecanismos/cambio-y-certeza.md`, que no está aprobado, llevada a apoyos que se
     encadenan. Es la decisión pendiente 2 de `docs/spec/lean/README.md`.
  2. El contrato: lo que un motor responde coincide con esas definiciones sobre lo que su
     estado se ve, y no cambia nada al responder.

  De Anclaje, Sostén necesita una sola cosa: saber si lo anclado cambió afuera. Eso lo define
  Anclaje (`Grafo.cambiado`, en `Modulos/AnclajeModelo.lean`), y Sostén da por cumplido su
  contrato: un nodo "cayó" si cambió afuera o si se retiró.

  El tipo de relación "se apoya en" es un nodo que el núcleo no nombra. Aquí es un parámetro
  de cada pregunta (`apoyo`).
-/
import SldbSpec.Modulos.AnclajeModelo
import SldbSpec.Modulos.Grafo
import SldbSpec.Modulos.Consulta

namespace SldbSpec

/-! ## Apoyarse, alcanzar, caer y estar en duda

  "Un hecho vale mientras se mantiene aquello en que se apoya. Cuando un apoyo se mueve, la
  consecuencia baja por las relaciones y no se lo lleva todo."
  (`docs/spec/principios/fundamentos.md`, principio 7)
-/

/-- `n` se apoya directamente en `m`: hay una relación de apoyo, no retirada, de `n` a `m`. -/
def Grafo.seApoya (g : Grafo) (apoyo n m : Ident) : Prop :=
  ∃ r ∈ g.relaciones, r.tipo = apoyo ∧ r.origen = n ∧ r.destino = m ∧
    ¬ g.retirado (.relacion r.ident)

/-- `n` alcanza a `m` siguiendo apoyos, en cero o más pasos. -/
inductive Grafo.Alcanza (g : Grafo) (apoyo : Ident) : Ident → Ident → Prop where
  | aqui (n : Ident) : Alcanza g apoyo n n
  | paso {n m k : Ident} : g.seApoya apoyo n m → Alcanza g apoyo m k → Alcanza g apoyo n k

/-- Un nodo cayó como apoyo si cambió afuera (lo dice Anclaje) o si se retiró. -/
def Grafo.caido (g : Grafo) (a : Ident) : Prop :=
  g.cambiado a ∨ g.retirado (.nodo a)

/-- Un nodo está en duda si alcanza, por apoyos, a un nodo caído. -/
def Grafo.enDuda (g : Grafo) (apoyo n : Ident) : Prop :=
  ∃ a, g.Alcanza apoyo n a ∧ g.caido a

/-- Retirar un nodo lo deja caído como apoyo: "la consecuencia baja como cualquier otro
    cambio". -/
theorem retirar_tumba (g : Grafo) (au : Autor) (a : Ident) (ha : a ∈ g.nodos)
    (hau : au.esCalculo = false) : (g.paso (.suma (.retirar au (.nodo a)))).caido a :=
  Or.inr (retirar_se_ve g au (.nodo a) ha hau).2.2

/-- Si un nodo cae, todo lo que lo alcanza queda en duda. -/
theorem caida_baja (g : Grafo) (apoyo n a : Ident) (hn : g.Alcanza apoyo n a)
    (hc : g.caido a) : g.enDuda apoyo n :=
  ⟨a, hn, hc⟩

/-- Un nodo que no alcanza a ningún nodo caído no está en duda: "la mayor parte del grafo no
    tiene ningún camino desde la función y no se entera". -/
theorem sin_camino_no_duda (g : Grafo) (apoyo n : Ident)
    (h : ∀ a, g.caido a → ¬ g.Alcanza apoyo n a) : ¬ g.enDuda apoyo n := by
  intro ⟨a, hn, hc⟩
  exact h a hc hn

/-- Notar un cambio no cambia qué está retirado. -/
theorem notarCambio_mismo_retirado (g : Grafo) (au : Autor) (a : Ident) (hu : Option Nat)
    (s : Sujeto) : (g.notarCambio au a hu).retirado s ↔ g.retirado s := by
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
  · intro ⟨f, hf, r1, r2, r3⟩
    refine ⟨f, ?_, r1, r2, r3⟩
    rcases hs.2.2.2 with e | e <;> rw [e]
    · exact hf
    · exact List.mem_cons_of_mem _ hf

/-- Notar un cambio no altera qué alcanza a qué: los apoyos son los mismos. -/
theorem notarCambio_mismos_apoyos (g : Grafo) (au : Autor) (a : Ident) (hu : Option Nat)
    (apoyo n m : Ident) :
    (g.notarCambio au a hu).seApoya apoyo n m ↔ g.seApoya apoyo n m := by
  have hs := notarCambio_solo_observa g au a hu
  have hret := notarCambio_mismo_retirado g au a hu
  simp only [Grafo.seApoya]
  rw [hs.2.1]
  constructor
  · intro ⟨r, hr, a1, a2, a3, a4⟩
    exact ⟨r, hr, a1, a2, a3, fun h => a4 ((hret _).mpr h)⟩
  · intro ⟨r, hr, a1, a2, a3, a4⟩
    exact ⟨r, hr, a1, a2, a3, fun h => a4 ((hret _).mp h)⟩

theorem alcanza_congr (g g' : Grafo) (apoyo : Ident)
    (h : ∀ n m, g'.seApoya apoyo n m ↔ g.seApoya apoyo n m) (n k : Ident)
    (ha : g'.Alcanza apoyo n k) : g.Alcanza apoyo n k := by
  induction ha with
  | aqui n => exact .aqui n
  | paso hs _ ih => exact .paso ((h _ _).mp hs) ih

/-- Notar un cambio en `a` solo puede hacer caer a `a`: cualquier otro nodo que quede caído
    ya lo estaba. -/
theorem notarCambio_caido_de (g : Grafo) (au : Autor) (a : Ident) (hu : Option Nat) (x : Ident)
    (hx : x ≠ a) (hc : (g.notarCambio au a hu).caido x) : g.caido x := by
  have hs := notarCambio_solo_observa g au a hu
  rcases hc with ⟨h0, f, hf, r1, r2, r3, r4⟩ | hr
  · left
    rw [hs.2.2.1] at h0 r4
    rcases hs.2.2.2 with e | e
    · rw [e] at hf; exact ⟨h0, f, hf, r1, r2, r3, r4⟩
    · rw [e] at hf
      simp at hf
      rcases hf with rfl | hf
      · simp at r1
        exact absurd r1.symm hx
      · exact ⟨h0, f, hf, r1, r2, r3, r4⟩
  · right
    exact (notarCambio_mismo_retirado g au a hu _).mp hr

/-- Y lo que estaba caído sigue caído. -/
theorem notarCambio_caido_a (g : Grafo) (au : Autor) (a : Ident) (hu : Option Nat) (x : Ident)
    (hc : g.caido x) : (g.notarCambio au a hu).caido x := by
  have hs := notarCambio_solo_observa g au a hu
  rcases hc with ⟨h0, f, hf, r⟩ | hr
  · left
    refine ⟨by rw [hs.2.2.1]; exact h0, f, ?_, by rw [hs.2.2.1]; exact r⟩
    rcases hs.2.2.2 with e | e <;> rw [e]
    · exact hf
    · exact List.mem_cons_of_mem _ hf
  · right
    exact (notarCambio_mismo_retirado g au a hu _).mpr hr

/-- Localidad: cuando cambia `a`, un nodo que no alcanza a `a` no entra en duda por eso. Si
    queda en duda, es que ya lo estaba. -/
theorem cambio_es_local (g : Grafo) (au : Autor) (a : Ident) (hu : Option Nat)
    (apoyo n : Ident) (hno : ¬ g.Alcanza apoyo n a)
    (hd : (g.notarCambio au a hu).enDuda apoyo n) : g.enDuda apoyo n := by
  obtain ⟨x, hx, hc⟩ := hd
  have hx' := alcanza_congr g _ apoyo (notarCambio_mismos_apoyos g au a hu apoyo) n x hx
  refine ⟨x, hx', notarCambio_caido_de g au a hu x ?_ hc⟩
  intro e
  exact hno (e ▸ hx')

/-- Notar un cambio no arregla nada: lo que estaba en duda sigue en duda. -/
theorem cambio_no_arregla (g : Grafo) (au : Autor) (a : Ident) (hu : Option Nat)
    (apoyo n : Ident) (hd : g.enDuda apoyo n) :
    (g.notarCambio au a hu).enDuda apoyo n := by
  obtain ⟨x, hx, hc⟩ := hd
  exact ⟨x, alcanza_congr _ g apoyo
    (fun n m => (notarCambio_mismos_apoyos g au a hu apoyo n m).symm) n x hx,
    notarCambio_caido_a g au a hu x hc⟩

/-- Limpiar lo calculado no cambia qué está retirado. -/
theorem limpiar_mismo_retirado (g : Grafo) (s : Sujeto) :
    (g.paso .limpiarCalculados).retirado s ↔ g.retirado s := by
  constructor
  · intro ⟨f, hf, r1, r2, r3⟩
    simp [Grafo.paso, Grafo.limpio, Grafo.noCalculados, List.mem_filter] at hf
    exact ⟨f, hf.1, r1, r2, r3⟩
  · exact retirado_permanece g _ s

/-- Tiene otro apoyo: se apoya directamente en algo que no está en duda. -/
def Grafo.tieneApoyoFirme (g : Grafo) (apoyo n : Ident) : Prop :=
  ∃ m, g.seApoya apoyo n m ∧ ¬ g.enDuda apoyo m



/-! ## Los estados (propuesta)

  DECISIÓN PENDIENTE (número 2 de `docs/spec/lean/README.md`): qué estado tiene un nodo con un
  apoyo caído y otro en pie. Lo que sigue coincide con lo que propusieron las tres revisiones
  del concilio y no está aprobado por JP.

  DECISIÓN PENDIENTE (número 1): el estado es del nodo. `docs/spec/estructuras.md` pone "en
  qué se apoya" en el hecho.

  "Movido" es solo el estado de aquí (`Estado.movido`): un nodo al que se le cayó un apoyo y
  le queda otro en pie. Que el ancla de un nodo notó un cambio se llama "cambió afuera"
  (`Grafo.cambiado`, de Anclaje). Los nombres de los estados no están aprobados.
-/

/-- El nodo no se apoya en nada. -/
def Grafo.sinApoyos (g : Grafo) (apoyo n : Ident) : Prop := ∀ m, ¬ g.seApoya apoyo n m

/-- `n` depende de `k`: llega a `k` siguiendo apoyos, en uno o más pasos. Es "qué depende de
    qué" (`modulos.md`). -/
def Grafo.Depende (g : Grafo) (apoyo n k : Ident) : Prop :=
  ∃ m, g.seApoya apoyo n m ∧ g.Alcanza apoyo m k

/-- Un nodo se sostiene si no cayó y, o no se apoya en nada, o se apoya en alguno que se
    sostiene. Es decir: hay una cadena de apoyos en pie desde él hasta una base.

    La definición es inductiva, así que un ciclo de apoyos no se sostiene a sí mismo: hace
    falta llegar a una base. -/
inductive Grafo.SeSostiene (g : Grafo) (apoyo : Ident) : Ident → Prop where
  | base {n : Ident} : ¬ g.caido n → g.sinApoyos apoyo n → SeSostiene g apoyo n
  | por {n m : Ident} : ¬ g.caido n → g.seApoya apoyo n m → SeSostiene g apoyo m →
      SeSostiene g apoyo n

/-- Algo de lo que el nodo depende cayó. -/
def Grafo.apoyoEnDuda (g : Grafo) (apoyo n : Ident) : Prop :=
  ∃ k, g.Depende apoyo n k ∧ g.caido k

/-- El nodo tiene al menos un apoyo que se sostiene. -/
def Grafo.apoyoEnPie (g : Grafo) (apoyo n : Ident) : Prop :=
  ∃ m, g.seApoya apoyo n m ∧ g.SeSostiene apoyo m

/-- El estado de un nodo por sus apoyos (`docs/spec/mecanismos/cambio-y-certeza.md`: "firme,
    movido, suelto", y "un nodo que no se apoya en nada no está en ninguno"). -/
inductive Estado where
  | firme
  | movido
  | suelto
  | sinApoyos
  deriving DecidableEq, Repr

/-- Cuándo un nodo está en cada estado.

    - sin apoyos: no se apoya en nada. No tiene certeza que medir.
    - firme: se apoya en algo, y nada de lo que depende cayó.
    - movido: algo de lo que depende cayó, y le queda un apoyo que se sostiene ("algo puede
      sostenerse por otro lado", principio 7).
    - suelto: algo de lo que depende cayó, y ningún apoyo suyo se sostiene.

    El estado mira los apoyos del nodo, no al nodo. Si el propio nodo cayó (su ancla notó un
    cambio, o se retiró) se dice aparte (`Vista.sabido`). -/
def Grafo.EnEstado (g : Grafo) (apoyo n : Ident) : Estado → Prop
  | .sinApoyos => g.sinApoyos apoyo n
  | .firme => ¬ g.sinApoyos apoyo n ∧ ¬ g.apoyoEnDuda apoyo n
  | .movido => g.apoyoEnDuda apoyo n ∧ g.apoyoEnPie apoyo n
  | .suelto => g.apoyoEnDuda apoyo n ∧ ¬ g.apoyoEnPie apoyo n

theorem apoyoEnDuda_tiene_apoyo (g : Grafo) (apoyo n : Ident) (h : g.apoyoEnDuda apoyo n) :
    ¬ g.sinApoyos apoyo n := by
  obtain ⟨_, ⟨m, hm, _⟩, _⟩ := h
  exact fun hs => hs m hm

/-- Un nodo no está en dos estados a la vez. -/
theorem estado_unico (g : Grafo) (apoyo n : Ident) (e e' : Estado)
    (h1 : g.EnEstado apoyo n e) (h2 : g.EnEstado apoyo n e') : e = e' := by
  have hd := apoyoEnDuda_tiene_apoyo g apoyo n
  cases e <;> cases e' <;> simp only [Grafo.EnEstado] at h1 h2 <;>
    first
    | rfl
    | exact absurd h2 (hd h1.1)
    | exact absurd h1 (hd h2.1)
    | exact absurd h2.1 h1.2
    | exact absurd h1.1 h2.2
    | exact absurd h2 h1.1
    | exact absurd h1 h2.1
    | exact absurd h2.2 h1.2
    | exact absurd h1.2 h2.2

/-- Cómo se une con el modelo: `enDuda` (de arriba) es que el nodo cayó o que cayó
    algo de lo que depende. -/
theorem enDuda_iff (g : Grafo) (apoyo n : Ident) :
    g.enDuda apoyo n ↔ g.caido n ∨ g.apoyoEnDuda apoyo n := by
  constructor
  · intro ⟨a, ha, hc⟩
    cases ha with
    | aqui => exact Or.inl hc
    | paso hs hr => exact Or.inr ⟨a, ⟨_, hs, hr⟩, hc⟩
  · intro h
    rcases h with hc | ⟨k, ⟨m, hs, hr⟩, hc⟩
    · exact ⟨n, .aqui n, hc⟩
    · exact ⟨k, .paso hs hr, hc⟩

/-- Un nodo firme que no cayó no está en duda. -/
theorem firme_sin_duda (g : Grafo) (apoyo n : Ident) (hf : g.EnEstado apoyo n .firme)
    (hc : ¬ g.caido n) : ¬ g.enDuda apoyo n := by
  intro hd
  rcases (enDuda_iff g apoyo n).mp hd with h | h
  · exact hc h
  · exact hf.2 h

/-- Lo que se sostiene no cayó. -/
theorem Grafo.SeSostiene.en_pie {g : Grafo} {apoyo n : Ident} (h : g.SeSostiene apoyo n) :
    ¬ g.caido n := by
  cases h with
  | base hc _ => exact hc
  | por hc _ _ => exact hc

/-! ## Sostenerse por otro lado, e independencia -/

/-- "Algo puede sostenerse por otro lado" (principio 7). Si a un nodo se le cae un apoyo y
    tiene otro que se sostiene, queda movido, no suelto. Es el párrafo que se apoyaba además
    en una prueba, y la prueba sigue igual (README, "Cuando el afuera se mueve"). -/
theorem otro_apoyo_sostiene (g : Grafo) (apoyo n a p : Ident) (ha : g.seApoya apoyo n a)
    (hc : g.caido a) (hp : g.seApoya apoyo n p) (hs : g.SeSostiene apoyo p) :
    g.EnEstado apoyo n .movido :=
  ⟨⟨a, ⟨a, ha, .aqui a⟩, hc⟩, ⟨p, hp, hs⟩⟩

/-- "Dos apoyos solo cuentan como dos si son independientes: si los dos dependen de lo mismo,
    caen juntos" (`docs/spec/principios/fundamentos.md`, fuente de apoyo). Si todos los apoyos
    de un nodo se apoyan en `x` y solo en `x`, y `x` cae, ninguno lo sostiene: el nodo queda
    suelto, tenga dos apoyos o veinte.

    No hizo falta definir "independencia": sale de que sostenerse es llegar a una base. -/
theorem caen_juntos (g : Grafo) (apoyo n x : Ident)
    (hx : ∀ m, g.seApoya apoyo n m → g.seApoya apoyo m x ∧ ∀ k, g.seApoya apoyo m k → k = x)
    (hc : g.caido x) (m0 : Ident) (h0 : g.seApoya apoyo n m0) :
    g.EnEstado apoyo n .suelto := by
  refine ⟨⟨x, ⟨m0, h0, .paso (hx m0 h0).1 (.aqui x)⟩, hc⟩, ?_⟩
  intro ⟨m, hm, hs⟩
  have ⟨h1, h2⟩ := hx m hm
  cases hs with
  | base _ hsin => exact hsin x h1
  | por _ hk hsk =>
    have := h2 _ hk
    subst this
    exact hsk.en_pie hc

/-- Un ciclo no cuenta como apoyo. Si desde un nodo no se llega a ninguna base (todo lo que
    alcanza se apoya a su vez en algo), el nodo no se sostiene. -/
theorem sin_base_no_se_sostiene (g : Grafo) (apoyo n : Ident)
    (h : ∀ k, g.Alcanza apoyo n k → ¬ g.sinApoyos apoyo k) : ¬ g.SeSostiene apoyo n := by
  intro hs
  induction hs with
  | base _ hsin => exact h _ (.aqui _) hsin
  | por _ hm _ ih => exact ih (fun k hk => h k (.paso hm hk))

/-- Retirar la única relación de apoyo de un nodo lo deja sin apoyos, no firme.

    Con `enDuda` solo, un nodo cuyo único apoyo cayó deja de estar en duda si alguien retira
    esa relación: ya no tiene camino hasta lo caído (decisión pendiente 24 de
    `docs/spec/lean/README.md`). Con los estados eso no pasa por firme: el nodo queda "sin
    apoyos", que es lo que es. No se apoya en nada, y no tiene certeza que medir. -/
theorem retirar_ultimo_apoyo (g : Grafo) (au : Autor) (apoyo n i : Ident)
    (hex : g.existe (.relacion i)) (hau : au.esCalculo = false)
    (hu : ∀ r ∈ g.relaciones, r.tipo = apoyo → r.origen = n → r.ident = i) :
    (g.paso (.suma (.retirar au (.relacion i)))).EnEstado apoyo n .sinApoyos := by
  have ⟨_, hr, hret⟩ := retirar_se_ve g au (.relacion i) hex hau
  intro m ⟨r, hrm, ht, ho, _, hno⟩
  rw [hr] at hrm
  rw [hu r hrm ht ho] at hno
  exact hno hret

/-! ## El estado es un hecho calculado

  "Lo que el sistema calcula a partir de eso es otra cosa: no tiene autoridad y se puede
  rehacer" (principio 7). El estado sale de las relaciones, las anclas y los hechos
  observados y declarados. No mira lo calculado. Por eso se rehace y da lo mismo.
-/

theorem caido_igual {g g' : Grafo} (h : g.IgualSinCalculados g') (a : Ident) :
    g.caido a ↔ g'.caido a := by
  simp only [Grafo.caido]
  exact or_congr ⟨cambiado_de h a, cambiado_de h.symm a⟩ (retirado_igual h _)

theorem seApoya_igual {g g' : Grafo} (h : g.IgualSinCalculados g') (apoyo n m : Ident) :
    g.seApoya apoyo n m ↔ g'.seApoya apoyo n m := by
  simp only [Grafo.seApoya]
  constructor
  · intro ⟨r, hr, a1, a2, a3, a4⟩
    exact ⟨r, (h.rels r).mp hr, a1, a2, a3, fun x => a4 ((retirado_igual h _).mpr x)⟩
  · intro ⟨r, hr, a1, a2, a3, a4⟩
    exact ⟨r, (h.rels r).mpr hr, a1, a2, a3, fun x => a4 ((retirado_igual h _).mp x)⟩

theorem alcanza_igual {g g' : Grafo} (h : g.IgualSinCalculados g') (apoyo n k : Ident) :
    g.Alcanza apoyo n k ↔ g'.Alcanza apoyo n k :=
  ⟨alcanza_congr g' g apoyo (fun n m => seApoya_igual h apoyo n m) n k,
   alcanza_congr g g' apoyo (fun n m => (seApoya_igual h apoyo n m).symm) n k⟩

theorem seSostiene_de {g g' : Grafo} (h : g.IgualSinCalculados g') (apoyo n : Ident)
    (hs : g.SeSostiene apoyo n) : g'.SeSostiene apoyo n := by
  induction hs with
  | base hc hsin =>
    exact .base (fun x => hc ((caido_igual h _).mpr x))
      (fun m hm => hsin m ((seApoya_igual h apoyo _ m).mpr hm))
  | por hc hm _ ih =>
    exact .por (fun x => hc ((caido_igual h _).mpr x)) ((seApoya_igual h apoyo _ _).mp hm) ih

theorem enEstado_de {g g' : Grafo} (h : g.IgualSinCalculados g') (apoyo n : Ident)
    (e : Estado) (he : g.EnEstado apoyo n e) : g'.EnEstado apoyo n e := by
  have hsin : g.sinApoyos apoyo n ↔ g'.sinApoyos apoyo n :=
    forall_congr' (fun m => not_congr (seApoya_igual h apoyo n m))
  have hduda : g.apoyoEnDuda apoyo n ↔ g'.apoyoEnDuda apoyo n := by
    constructor
    · intro ⟨k, ⟨m, hm, hk⟩, hc⟩
      exact ⟨k, ⟨m, (seApoya_igual h apoyo n m).mp hm, (alcanza_igual h apoyo m k).mp hk⟩,
        (caido_igual h k).mp hc⟩
    · intro ⟨k, ⟨m, hm, hk⟩, hc⟩
      exact ⟨k, ⟨m, (seApoya_igual h apoyo n m).mpr hm, (alcanza_igual h apoyo m k).mpr hk⟩,
        (caido_igual h k).mpr hc⟩
  have hpie : g.apoyoEnPie apoyo n ↔ g'.apoyoEnPie apoyo n := by
    constructor
    · intro ⟨m, hm, hs⟩
      exact ⟨m, (seApoya_igual h apoyo n m).mp hm, seSostiene_de h apoyo m hs⟩
    · intro ⟨m, hm, hs⟩
      exact ⟨m, (seApoya_igual h apoyo n m).mpr hm, seSostiene_de h.symm apoyo m hs⟩
  cases e <;> simp only [Grafo.EnEstado] at he ⊢
  · exact ⟨fun x => he.1 (hsin.mpr x), fun x => he.2 (hduda.mpr x)⟩
  · exact ⟨hduda.mp he.1, hpie.mp he.2⟩
  · exact ⟨hduda.mp he.1, fun x => he.2 (hpie.mpr x)⟩
  · exact hsin.mp he

theorem igual_de_noCalculados {g g' : Grafo} (hr : g.relaciones = g'.relaciones)
    (hh : g.noCalculados = g'.noCalculados) : g.IgualSinCalculados g' := by
  refine ⟨fun r => by rw [hr], fun x hx => ?_⟩
  have a : x ∈ g.noCalculados ↔ x ∈ g.hechos := by
    simp [Grafo.noCalculados, List.mem_filter, hx]
  have b : x ∈ g'.noCalculados ↔ x ∈ g'.hechos := by
    simp [Grafo.noCalculados, List.mem_filter, hx]
  rw [← a, ← b, hh]

/-- Localidad de los cuatro estados. Si dos grafos tienen los mismos apoyos y los mismos nodos
    caídos salvo quizá `a`, un nodo que no alcanza a `a` tiene el mismo estado en los dos. -/
theorem enEstado_local {g g' : Grafo} {apoyo a : Ident}
    (hs : ∀ n m, g'.seApoya apoyo n m ↔ g.seApoya apoyo n m)
    (hc : ∀ k, k ≠ a → (g'.caido k ↔ g.caido k)) (x : Ident)
    (hno : ¬ g.Alcanza apoyo x a) (e : Estado) :
    g'.EnEstado apoyo x e ↔ g.EnEstado apoyo x e := by
  have halc : ∀ n k, g'.Alcanza apoyo n k ↔ g.Alcanza apoyo n k := fun n k =>
    ⟨alcanza_congr g g' apoyo hs n k, alcanza_congr g' g apoyo (fun n m => (hs n m).symm) n k⟩
  have hne : ∀ y, ¬ g.Alcanza apoyo y a → y ≠ a := fun y hy e => hy (e ▸ .aqui y)
  have baja : ∀ y m, ¬ g.Alcanza apoyo y a → g.seApoya apoyo y m → ¬ g.Alcanza apoyo m a :=
    fun y m hy hm hma => hy (.paso hm hma)
  have s1 : ∀ y, g'.SeSostiene apoyo y → ¬ g.Alcanza apoyo y a → g.SeSostiene apoyo y := by
    intro y hy
    induction hy with
    | base hc' hsin =>
      intro hy
      exact .base (fun c => hc' ((hc _ (hne _ hy)).mpr c)) (fun m hm => hsin m ((hs _ m).mpr hm))
    | por hc' hm _ ih =>
      intro hy
      exact .por (fun c => hc' ((hc _ (hne _ hy)).mpr c)) ((hs _ _).mp hm)
        (ih (baja _ _ hy ((hs _ _).mp hm)))
  have s2 : ∀ y, g.SeSostiene apoyo y → ¬ g.Alcanza apoyo y a → g'.SeSostiene apoyo y := by
    intro y hy
    induction hy with
    | base hc' hsin =>
      intro hy
      exact .base (fun c => hc' ((hc _ (hne _ hy)).mp c)) (fun m hm => hsin m ((hs _ m).mp hm))
    | por hc' hm _ ih =>
      intro hy
      exact .por (fun c => hc' ((hc _ (hne _ hy)).mp c)) ((hs _ _).mpr hm) (ih (baja _ _ hy hm))
  have hsin : g'.sinApoyos apoyo x ↔ g.sinApoyos apoyo x :=
    forall_congr' (fun m => not_congr (hs x m))
  have hduda : g'.apoyoEnDuda apoyo x ↔ g.apoyoEnDuda apoyo x := by
    constructor
    · intro ⟨k, ⟨m, hm, hk⟩, hck⟩
      have hm' := (hs x m).mp hm
      have hk' := (halc m k).mp hk
      exact ⟨k, ⟨m, hm', hk'⟩, (hc k (fun e => hno (.paso hm' (e ▸ hk')))).mp hck⟩
    · intro ⟨k, ⟨m, hm, hk⟩, hck⟩
      exact ⟨k, ⟨m, (hs x m).mpr hm, (halc m k).mpr hk⟩,
        (hc k (fun e => hno (.paso hm (e ▸ hk)))).mpr hck⟩
  have hpie : g'.apoyoEnPie apoyo x ↔ g.apoyoEnPie apoyo x := by
    constructor
    · intro ⟨m, hm, hsm⟩
      have hm' := (hs x m).mp hm
      exact ⟨m, hm', s1 m hsm (baja x m hno hm')⟩
    · intro ⟨m, hm, hsm⟩
      exact ⟨m, (hs x m).mpr hm, s2 m hsm (baja x m hno hm)⟩
  cases e <;> simp only [Grafo.EnEstado, hsin, hduda, hpie]

/-- Un cambio es local para los cuatro estados: cuando cambia `a`, un nodo que no alcanza a
    `a` queda en el mismo estado. Antes estaba probado solo para "en duda". -/
theorem cambio_es_local_para_el_estado (g : Grafo) (au : Autor) (a : Ident) (hu : Option Nat)
    (apoyo x : Ident) (hno : ¬ g.Alcanza apoyo x a) (e : Estado) :
    (g.notarCambio au a hu).EnEstado apoyo x e ↔ g.EnEstado apoyo x e :=
  enEstado_local (notarCambio_mismos_apoyos g au a hu apoyo)
    (fun k hk => ⟨notarCambio_caido_de g au a hu k hk, notarCambio_caido_a g au a hu k⟩) x hno e

theorem limpiar_igual (g : Grafo) : (g.paso .limpiarCalculados).IgualSinCalculados g :=
  have h := limpiar_conserva g
  igual_de_noCalculados h.2.2 h.1

theorem recalcular_igual (g : Grafo) (c : Calculo) :
    (g.paso (.recalcular c)).IgualSinCalculados g :=
  igual_de_noCalculados (recalcular_conserva_resto g c).2 (recalcular_conserva g c)

/-- Borrar lo calculado, o rehacerlo con cualquier cálculo, no cambia el estado de ningún
    nodo. -/
theorem estado_no_mira_calculados (g : Grafo) (c : Calculo) (apoyo n : Ident) (e : Estado) :
    ((g.paso .limpiarCalculados).EnEstado apoyo n e ↔ g.EnEstado apoyo n e) ∧
    ((g.paso (.recalcular c)).EnEstado apoyo n e ↔ g.EnEstado apoyo n e) :=
  ⟨⟨enEstado_de (limpiar_igual g) apoyo n e, enEstado_de (limpiar_igual g).symm apoyo n e⟩,
   ⟨enEstado_de (recalcular_igual g c) apoyo n e,
    enEstado_de (recalcular_igual g c).symm apoyo n e⟩⟩

/-! ## Calcular el estado

  Las definiciones de arriba dicen qué es cada cosa. Aquí se calculan, y se prueba que el
  cálculo coincide. Es lo que usa la instancia de referencia, y lo que muestra que el estado
  de un nodo se puede decidir siempre.
-/

/-- Un camino por una lista de aristas, en cero o más pasos. -/
inductive Camino (es : List (Ident × Ident)) : Ident → Ident → Prop where
  | aqui (n : Ident) : Camino es n n
  | paso {n m k : Ident} : (n, m) ∈ es → Camino es m k → Camino es n k

theorem Camino.trans {es : List (Ident × Ident)} {a b c : Ident} (h1 : Camino es a b)
    (h2 : Camino es b c) : Camino es a c := by
  induction h1 with
  | aqui => exact h2
  | paso he _ ih => exact .paso he (ih h2)

theorem Camino.mono {es es' : List (Ident × Ident)} (hs : ∀ e ∈ es, e ∈ es') {a b : Ident}
    (h : Camino es a b) : Camino es' a b := by
  induction h with
  | aqui => exact .aqui _
  | paso he _ ih => exact .paso (hs _ he) ih

/-- Si hay camino, o no se movió o llegó por alguna arista. -/
theorem Camino.llega {es : List (Ident × Ident)} {a b : Ident} (h : Camino es a b) :
    a = b ∨ b ∈ es.map (·.2) := by
  induction h with
  | aqui => exact Or.inl rfl
  | paso he _ ih =>
    rcases ih with rfl | ih
    · exact Or.inr (List.mem_map.mpr ⟨_, he, rfl⟩)
    · exact Or.inr ih

/-- Decidir si hay camino. Recorre la lista de aristas: un camino o no usa la primera
    arista, o llega a su origen sin usarla y sale de su destino sin usarla. No necesita
    contar pasos ni recordar por dónde pasó, y termina aunque haya ciclos. -/
def alc : List (Ident × Ident) → Ident → Ident → Bool
  | [], n, m => n == m
  | e :: es, n, m => alc es n m || (alc es n e.1 && alc es e.2 m)

theorem camino_parte (e : Ident × Ident) (es : List (Ident × Ident)) {n m : Ident}
    (h : Camino (e :: es) n m) : Camino es n m ∨ (Camino es n e.1 ∧ Camino es e.2 m) := by
  induction h with
  | aqui => exact Or.inl (.aqui _)
  | @paso a b c he _ ih =>
    rcases List.mem_cons.mp he with heq | hin
    · have h1 : a = e.1 := by rw [← heq]
      have h2 : b = e.2 := by rw [← heq]
      subst h1 h2
      rcases ih with ih | ⟨_, ih⟩
      · exact Or.inr ⟨.aqui _, ih⟩
      · exact Or.inr ⟨.aqui _, ih⟩
    · rcases ih with ih | ⟨ih1, ih2⟩
      · exact Or.inl (.paso hin ih)
      · exact Or.inr ⟨.paso hin ih1, ih2⟩

theorem alc_iff (es : List (Ident × Ident)) (n m : Ident) :
    alc es n m = true ↔ Camino es n m := by
  induction es generalizing n m with
  | nil =>
    simp only [alc, beq_iff_eq]
    constructor
    · intro h; subst h; exact .aqui _
    · intro h
      cases h with
      | aqui => rfl
      | paso he _ => cases he
  | cons e es ih =>
    simp only [alc, Bool.or_eq_true, Bool.and_eq_true, ih]
    constructor
    · intro h
      have sub : ∀ x ∈ es, x ∈ e :: es := fun x hx => List.mem_cons_of_mem _ hx
      rcases h with h | ⟨h1, h2⟩
      · exact h.mono sub
      · exact (h1.mono sub).trans (.paso List.mem_cons_self (h2.mono sub))
    · exact camino_parte e es

/-- Las aristas de apoyo de un grafo: las relaciones de ese tipo que no están retiradas. -/
def Grafo.aristas (g : Grafo) (apoyo : Ident) : List (Ident × Ident) :=
  (g.relaciones.filter (fun r => r.tipo = apoyo ∧ ¬ g.retirado (.relacion r.ident))).map
    (fun r => (r.origen, r.destino))

theorem aristas_iff (g : Grafo) (apoyo n m : Ident) :
    (n, m) ∈ g.aristas apoyo ↔ g.seApoya apoyo n m := by
  simp only [Grafo.aristas, Grafo.seApoya, List.mem_map, List.mem_filter, decide_eq_true_eq,
    Prod.mk.injEq]
  constructor
  · intro ⟨r, ⟨hr, ht, hno⟩, ho, hd⟩
    exact ⟨r, hr, ht, ho, hd, hno⟩
  · intro ⟨r, hr, ht, ho, hd, hno⟩
    exact ⟨r, ⟨hr, ht, hno⟩, ho, hd⟩

theorem alcanza_iff_camino (g : Grafo) (apoyo n k : Ident) :
    g.Alcanza apoyo n k ↔ Camino (g.aristas apoyo) n k := by
  constructor
  · intro h
    induction h with
    | aqui => exact .aqui _
    | paso hs _ ih => exact .paso ((aristas_iff g apoyo _ _).mpr hs) ih
  · intro h
    induction h with
    | aqui => exact .aqui _
    | paso he _ ih => exact .paso ((aristas_iff g apoyo _ _).mp he) ih

/-- De qué depende un nodo, calculado. -/
def Grafo.dependeDeL (g : Grafo) (apoyo n : Ident) : List Ident :=
  let es := g.aristas apoyo
  (es.map (·.2)).filter (fun k => es.any (fun e => e.1 == n && alc es e.2 k))

theorem mem_dependeDeL (g : Grafo) (apoyo n k : Ident) :
    k ∈ g.dependeDeL apoyo n ↔ g.Depende apoyo n k := by
  simp only [Grafo.dependeDeL, List.mem_filter, List.any_eq_true, Bool.and_eq_true,
    beq_iff_eq, alc_iff, Grafo.Depende]
  constructor
  · intro ⟨_, ⟨a, b⟩, he, h1, h2⟩
    simp only at h1 h2
    subst h1
    exact ⟨b, (aristas_iff g apoyo _ _).mp he, (alcanza_iff_camino g apoyo _ _).mpr h2⟩
  · intro ⟨m, hm, hk⟩
    have he := (aristas_iff g apoyo _ _).mpr hm
    have hc := (alcanza_iff_camino g apoyo _ _).mp hk
    refine ⟨?_, (n, m), he, rfl, hc⟩
    rcases hc.llega with rfl | h
    · exact List.mem_map.mpr ⟨_, he, rfl⟩
    · exact h

/-- Quiénes dependen de un nodo, calculado. -/
def Grafo.dependientesL (g : Grafo) (apoyo a : Ident) : List Ident :=
  let es := g.aristas apoyo
  (es.map (·.1)).filter (fun x => es.any (fun e => e.1 == x && alc es e.2 a))

theorem mem_dependientesL (g : Grafo) (apoyo a x : Ident) :
    x ∈ g.dependientesL apoyo a ↔ g.Depende apoyo x a := by
  simp only [Grafo.dependientesL, List.mem_filter, List.any_eq_true, Bool.and_eq_true,
    beq_iff_eq, alc_iff, Grafo.Depende]
  constructor
  · intro ⟨_, ⟨p, b⟩, he, h1, h2⟩
    simp only at h1 h2
    subst h1
    exact ⟨b, (aristas_iff g apoyo _ _).mp he, (alcanza_iff_camino g apoyo _ _).mpr h2⟩
  · intro ⟨m, hm, hk⟩
    have he := (aristas_iff g apoyo _ _).mpr hm
    exact ⟨List.mem_map.mpr ⟨_, he, rfl⟩, (x, m), he, rfl,
      (alcanza_iff_camino g apoyo _ _).mp hk⟩

/-! ### Decidir si un nodo cayó -/

instance (g : Grafo) (a : Ident) : Decidable (g.caido a) :=
  inferInstanceAs (Decidable (g.cambiado a ∨ g.retirado (.nodo a)))

/-! ### Decidir el estado -/

def Grafo.tieneApoyosB (g : Grafo) (apoyo n : Ident) : Bool :=
  (g.aristas apoyo).any (fun e => e.1 == n)

theorem tieneApoyosB_iff (g : Grafo) (apoyo n : Ident) :
    g.tieneApoyosB apoyo n = true ↔ ¬ g.sinApoyos apoyo n := by
  simp only [Grafo.tieneApoyosB, List.any_eq_true, beq_iff_eq, Grafo.sinApoyos]
  constructor
  · intro ⟨⟨a, b⟩, he, h1⟩ hs
    simp only at h1; subst h1
    exact hs b ((aristas_iff g apoyo _ _).mp he)
  · intro h
    apply Classical.byContradiction
    intro hno
    exact h (fun m hm => hno ⟨(n, m), (aristas_iff g apoyo _ _).mpr hm, rfl⟩)

def Grafo.apoyoEnDudaB (g : Grafo) (apoyo n : Ident) : Bool :=
  (g.dependeDeL apoyo n).any (fun k => decide (g.caido k))

theorem apoyoEnDudaB_iff (g : Grafo) (apoyo n : Ident) :
    g.apoyoEnDudaB apoyo n = true ↔ g.apoyoEnDuda apoyo n := by
  simp only [Grafo.apoyoEnDudaB, List.any_eq_true, decide_eq_true_eq, mem_dependeDeL,
    Grafo.apoyoEnDuda]

/-- Las aristas cuyos dos extremos siguen en pie. -/
def Grafo.enPie (g : Grafo) (apoyo : Ident) : List (Ident × Ident) :=
  (g.aristas apoyo).filter (fun e => ¬ g.caido e.1 ∧ ¬ g.caido e.2)

/-- Si un nodo se sostiene, calculado: no cayó, y por aristas en pie llega a un nodo que no
    se apoya en nada. -/
def Grafo.seSostieneB (g : Grafo) (apoyo m : Ident) : Bool :=
  decide (¬ g.caido m) &&
    (m :: (g.enPie apoyo).map (·.2)).any (fun b =>
      alc (g.enPie apoyo) m b && !g.tieneApoyosB apoyo b)

theorem seSostiene_camino (g : Grafo) (apoyo m b : Ident) (hc : ¬ g.caido m)
    (h : Camino (g.enPie apoyo) m b) (hb : g.sinApoyos apoyo b) : g.SeSostiene apoyo m := by
  induction h with
  | aqui => exact .base hc hb
  | paso he _ ih =>
    simp only [Grafo.enPie, List.mem_filter, decide_eq_true_eq] at he
    exact .por hc ((aristas_iff g apoyo _ _).mp he.1) (ih he.2.2 hb)

theorem camino_de_seSostiene (g : Grafo) (apoyo m : Ident) (h : g.SeSostiene apoyo m) :
    ∃ b, Camino (g.enPie apoyo) m b ∧ g.sinApoyos apoyo b := by
  induction h with
  | base _ hsin => exact ⟨_, .aqui _, hsin⟩
  | por hc hm hs ih =>
    obtain ⟨b, hcam, hb⟩ := ih
    refine ⟨b, .paso ?_ hcam, hb⟩
    simp only [Grafo.enPie, List.mem_filter, decide_eq_true_eq]
    exact ⟨(aristas_iff g apoyo _ _).mpr hm, hc, hs.en_pie⟩

theorem seSostieneB_iff (g : Grafo) (apoyo m : Ident) :
    g.seSostieneB apoyo m = true ↔ g.SeSostiene apoyo m := by
  simp only [Grafo.seSostieneB, Bool.and_eq_true, decide_eq_true_eq, List.any_eq_true,
    alc_iff, Bool.not_eq_true']
  constructor
  · intro ⟨hc, b, _, hcam, hb⟩
    refine seSostiene_camino g apoyo m b hc hcam ?_
    apply Classical.byContradiction
    intro hno
    rw [(tieneApoyosB_iff g apoyo b).mpr hno] at hb
    cases hb
  · intro h
    obtain ⟨b, hcam, hb⟩ := camino_de_seSostiene g apoyo m h
    refine ⟨h.en_pie, b, ?_, hcam, ?_⟩
    · rcases hcam.llega with rfl | hl
      · exact List.mem_cons_self
      · exact List.mem_cons_of_mem _ hl
    · cases ht : g.tieneApoyosB apoyo b with
      | false => rfl
      | true => exact absurd hb ((tieneApoyosB_iff g apoyo b).mp ht)

def Grafo.apoyoEnPieB (g : Grafo) (apoyo n : Ident) : Bool :=
  (g.aristas apoyo).any (fun e => e.1 == n && g.seSostieneB apoyo e.2)

theorem apoyoEnPieB_iff (g : Grafo) (apoyo n : Ident) :
    g.apoyoEnPieB apoyo n = true ↔ g.apoyoEnPie apoyo n := by
  simp only [Grafo.apoyoEnPieB, List.any_eq_true, Bool.and_eq_true, beq_iff_eq,
    seSostieneB_iff, Grafo.apoyoEnPie]
  constructor
  · intro ⟨⟨a, b⟩, he, h1, h2⟩
    simp only at h1 h2; subst h1
    exact ⟨b, (aristas_iff g apoyo _ _).mp he, h2⟩
  · intro ⟨m, hm, hs⟩
    exact ⟨(n, m), (aristas_iff g apoyo _ _).mpr hm, rfl, hs⟩

/-- El estado de un nodo, calculado. -/
def Grafo.estado (g : Grafo) (apoyo n : Ident) : Estado :=
  if g.tieneApoyosB apoyo n then
    if g.apoyoEnDudaB apoyo n then
      if g.apoyoEnPieB apoyo n then .movido else .suelto
    else .firme
  else .sinApoyos

/-- El estado calculado es el estado: todo nodo está en uno, y es ese. -/
theorem estado_correcto (g : Grafo) (apoyo n : Ident) :
    g.EnEstado apoyo n (g.estado apoyo n) := by
  simp only [Grafo.estado]
  cases ha : g.tieneApoyosB apoyo n with
  | false =>
    have : ¬ ¬ g.sinApoyos apoyo n := fun x => by
      rw [(tieneApoyosB_iff g apoyo n).mpr x] at ha; cases ha
    exact Classical.not_not.mp this
  | true =>
    have hta := (tieneApoyosB_iff g apoyo n).mp ha
    cases hd : g.apoyoEnDudaB apoyo n with
    | false =>
      exact ⟨hta, fun x => by rw [(apoyoEnDudaB_iff g apoyo n).mpr x] at hd; cases hd⟩
    | true =>
      have hdu := (apoyoEnDudaB_iff g apoyo n).mp hd
      cases hp : g.apoyoEnPieB apoyo n with
      | false =>
        exact ⟨hdu, fun x => by rw [(apoyoEnPieB_iff g apoyo n).mpr x] at hp; cases hp⟩
      | true => exact ⟨hdu, (apoyoEnPieB_iff g apoyo n).mp hp⟩

/-- Y al revés: si un nodo está en un estado, es el calculado. -/
theorem estado_es_el_calculado (g : Grafo) (apoyo n : Ident) (e : Estado)
    (h : g.EnEstado apoyo n e) : e = g.estado apoyo n :=
  estado_unico g apoyo n _ _ h (estado_correcto g apoyo n)

/-! ## La certeza de una zona

  "La certeza de una zona es una cuenta: de los nodos que devuelve una consulta, cuántos están
  firmes, movidos y sueltos" (`docs/spec/mecanismos/cambio-y-certeza.md`).
-/

/-- La cuenta de una zona. `sinMirar` son los nodos de los que no se pudo decir el estado. -/
structure Cuenta where
  firmes : Nat := 0
  movidos : Nat := 0
  sueltos : Nat := 0
  sinApoyos : Nat := 0
  sinMirar : Nat := 0
  deriving DecidableEq, Repr

def Cuenta.sumar (c : Cuenta) : Option Estado → Cuenta
  | some .firme => { c with firmes := c.firmes + 1 }
  | some .movido => { c with movidos := c.movidos + 1 }
  | some .suelto => { c with sueltos := c.sueltos + 1 }
  | some .sinApoyos => { c with sinApoyos := c.sinApoyos + 1 }
  | none => { c with sinMirar := c.sinMirar + 1 }

def Cuenta.de (l : List (Option Estado)) : Cuenta := l.foldl Cuenta.sumar {}

/-- La cuenta de una zona en el modelo. -/
def Grafo.zona (g : Grafo) (apoyo : Ident) (ids : List Ident) : Cuenta :=
  Cuenta.de (ids.map (fun n => some (g.estado apoyo n)))

/-! ## El módulo -/

/-- Lo que Sostén dice de un nodo: su estado por sus apoyos y si él mismo cayó, o que no se
    pudo mirar. -/
structure Dictamen where
  estado : Estado
  cayo : Bool
  deriving DecidableEq, Repr

/-- El dictamen de un nodo que sí se miró. "No se pudo mirar" es el de todo el kernel
    (`Vista.noSeMiro`): no se puede construir sin un aviso que diga por qué. -/
@[match_pattern] abbrev Vista.sabido (e : Estado) (cayo : Bool) : Vista Dictamen := .vio ⟨e, cayo⟩

def Vista.estado? : Vista Dictamen → Option Estado
  | .vio d => some d.estado
  | .noSeMiro _ _ => none

/-- Una implementación del módulo Sostén sobre un estado `S`. Cada pregunta lleva el tipo de
    relación por el que baja el cambio (`apoyo`).

    Sostén no tiene operaciones que escriban: "no arregla nada" (`modulos.md`). -/
structure ModuloSosten (S : Type) where
  /-- De qué depende un nodo. -/
  dependeDe : S → (apoyo n : Ident) → S × Mirada Ident
  /-- Quiénes dependen de un nodo: a quién le baja un cambio suyo. -/
  dependientes : S → (apoyo a : Ident) → S × Mirada Ident
  /-- El estado de un nodo. -/
  estado : S → (apoyo n : Ident) → S × Vista Dictamen

namespace ModuloSosten

variable {S Q α : Type}

/-- El contrato, respecto de un módulo Grafo (cómo se ve el estado) y de un módulo Consulta
    (cuándo el motor está listo para responder: Sostén mira por Consulta). -/
structure Cumple (m : ModuloSosten S) (G : ModuloGrafo S) (C : ModuloConsulta S Q α) : Prop where
  /-- Preguntar a Sostén no cambia lo que se ve. Es lo que le impide arreglar. -/
  dependeDe_no_cambia : ∀ s apoyo n, G.ver (m.dependeDe s apoyo n).1 = G.ver s
  dependientes_no_cambia : ∀ s apoyo a, G.ver (m.dependientes s apoyo a).1 = G.ver s
  estado_no_cambia : ∀ s apoyo n, G.ver (m.estado s apoyo n).1 = G.ver s
  /-- Toda respuesta trae un aviso por cada cosa que dice que quedó sin mirar. -/
  dependeDe_bien : ∀ s apoyo n, (m.dependeDe s apoyo n).2.Bien
  dependientes_bien : ∀ s apoyo a, (m.dependientes s apoyo a).2.Bien
  /-- Lo que dice que un nodo depende coincide con el modelo. -/
  dependeDe_fiel : ∀ s apoyo n,
    (m.dependeDe s apoyo n).2.respuesta.Honesta (fun k => (G.ver s).Depende apoyo n k)
  /-- Lo que dice que depende de un nodo coincide con el modelo. -/
  dependientes_fiel : ∀ s apoyo a,
    (m.dependientes s apoyo a).2.respuesta.Honesta (fun x => (G.ver s).Depende apoyo x a)
  /-- Si dice un estado, es el del modelo; y dice que el nodo cayó solo si cayó. -/
  estado_cierto : ∀ s apoyo n e c, (m.estado s apoyo n).2 = .sabido e c →
    (G.ver s).EnEstado apoyo n e ∧ (c = true ↔ (G.ver s).caido n)
  /-- En un estado listo siempre mira todo y siempre dice el estado. -/
  listo_dependeDe : ∀ s apoyo n, C.listo s → (m.dependeDe s apoyo n).2.respuesta.alcance = .todo
  listo_dependientes : ∀ s apoyo a, C.listo s → (m.dependientes s apoyo a).2.respuesta.alcance = .todo
  listo_estado : ∀ s apoyo n, C.listo s → ∃ e c, (m.estado s apoyo n).2 = .sabido e c

/-! ## Lo que sale de las leyes -/

/-- El estado que el motor dice es el que el modelo calcula. -/
theorem estado_es_el_del_modelo (m : ModuloSosten S) (G : ModuloGrafo S)
    (C : ModuloConsulta S Q α) (h : m.Cumple G C) (s : S) (apoyo n : Ident) (e : Estado)
    (c : Bool) (hd : (m.estado s apoyo n).2 = .sabido e c) :
    e = (G.ver s).estado apoyo n ∧ c = decide ((G.ver s).caido n) := by
  have ⟨he, hc⟩ := h.estado_cierto s apoyo n e c hd
  refine ⟨estado_es_el_calculado _ apoyo n e he, ?_⟩
  cases c with
  | true => simp [hc.mp rfl]
  | false =>
    have : ¬ (G.ver s).caido n := fun x => by cases hc.mpr x
    simp [this]

/-- El estado es un hecho calculado: se rehace y da lo mismo. Si se borra lo calculado o se
    rehace con cualquier cálculo, y el motor vuelve a decir el estado de un nodo, dice el
    mismo. -/
theorem estado_se_rehace_igual (m : ModuloSosten S) (G : ModuloGrafo S)
    (C : ModuloConsulta S Q α) (h : m.Cumple G C) (hG : G.Cumple) (s : S) (cal : Calculo)
    (op : Op) (hop : op = .limpiarCalculados ∨ op = .recalcular cal) (apoyo n : Ident)
    (e e' : Estado) (c c' : Bool) (h1 : (m.estado s apoyo n).2 = .sabido e c)
    (h2 : (m.estado (G.paso s op) apoyo n).2 = .sabido e' c') : e = e' ∧ c = c' := by
  have ⟨a1, b1⟩ := h.estado_cierto _ apoyo n e c h1
  have ⟨a2, b2⟩ := h.estado_cierto _ apoyo n e' c' h2
  obtain ⟨i, t, _, he, _, _⟩ := hG.fiel s op
  have hcon : ((G.ver s).con i t).IgualSinCalculados (G.ver s) :=
    ⟨fun _ => Iff.rfl, fun _ _ => Iff.rfl⟩
  have hig : (G.ver (G.paso s op)).IgualSinCalculados (G.ver s) := by
    refine he.igualSinCalculados.symm.trans (Grafo.IgualSinCalculados.trans ?_ hcon)
    rcases hop with rfl | rfl
    · exact limpiar_igual _
    · exact recalcular_igual _ _
  refine ⟨estado_unico _ apoyo n _ _ a1 (enEstado_de hig apoyo n e' a2), ?_⟩
  have : c = true ↔ c' = true := b1.trans ((caido_igual hig n).symm.trans b2.symm)
  cases c <;> cases c' <;> simp at this ⊢

/-- Después de preparar, el motor dice el estado de cualquier nodo, y es el del modelo sobre
    lo que se veía antes. Es la propiedad que un test compara. -/
theorem preparar_y_estado (m : ModuloSosten S) (G : ModuloGrafo S) (C : ModuloConsulta S Q α)
    (L : Lenguaje Q α) (h : m.Cumple G C) (hC : C.Cumple G L) (s : S) (apoyo n : Ident) :
    (m.estado (C.preparar s) apoyo n).2 =
      .sabido ((G.ver s).estado apoyo n) (decide ((G.ver s).caido n)) := by
  obtain ⟨e, c, hd⟩ := h.listo_estado (C.preparar s) apoyo n (hC.preparar_listo s)
  have := estado_es_el_del_modelo m G C h _ apoyo n e c hd
  rw [hC.preparar_no_cambia] at this
  rw [hd, this.1, this.2]

/-- La consecuencia baja: si un nodo cayó, todo lo que el motor entrega como dependiente suyo
    está en duda (en el sentido del modelo). -/
theorem cambio_baja (m : ModuloSosten S) (G : ModuloGrafo S) (C : ModuloConsulta S Q α)
    (h : m.Cumple G C) (s : S) (apoyo a x : Ident) (hc : (G.ver s).caido a)
    (hx : x ∈ (m.dependientes s apoyo a).2.respuesta.hallado) : (G.ver s).enDuda apoyo x :=
  (enDuda_iff _ apoyo x).mpr (Or.inr ⟨a, (h.dependientes_fiel s apoyo a).no_inventa x hx, hc⟩)

/-- Y no se lo lleva todo: si el motor dice que miró todo, lo que no entregó no depende del
    nodo. "La mayor parte del grafo no tiene ningún camino desde la función y no se entera." -/
theorem fuera_no_se_entera (m : ModuloSosten S) (G : ModuloGrafo S) (C : ModuloConsulta S Q α)
    (h : m.Cumple G C) (s : S) (apoyo a x : Ident)
    (ht : (m.dependientes s apoyo a).2.respuesta.alcance = .todo)
    (hx : x ∉ (m.dependientes s apoyo a).2.respuesta.hallado) : ¬ (G.ver s).Depende apoyo x a :=
  fun hd => hx ((h.dependientes_fiel s apoyo a).todo_es_todo ht x hd)

/-- Si el motor dice que un nodo está firme y que no cayó, el nodo no está en duda. -/
theorem firme_no_miente (m : ModuloSosten S) (G : ModuloGrafo S) (C : ModuloConsulta S Q α)
    (h : m.Cumple G C) (s : S) (apoyo n : Ident)
    (hd : (m.estado s apoyo n).2 = .sabido .firme false) : ¬ (G.ver s).enDuda apoyo n := by
  have ⟨he, hc⟩ := h.estado_cierto s apoyo n _ _ hd
  exact firme_sin_duda _ apoyo n he (fun x => by cases hc.mpr x)

/-- La certeza de una zona: se pregunta el estado de cada nodo y se cuenta. No es una
    operación más del motor. -/
def zona (m : ModuloSosten S) (s : S) (apoyo : Ident) (ids : List Ident) : Cuenta :=
  Cuenta.de (ids.map (fun n => (m.estado s apoyo n).2.estado?))

/-- En un estado listo, la cuenta de una zona es la del modelo, y no queda nada sin mirar. -/
theorem zona_lista (m : ModuloSosten S) (G : ModuloGrafo S) (C : ModuloConsulta S Q α)
    (h : m.Cumple G C) (s : S) (hl : C.listo s) (apoyo : Ident) (ids : List Ident) :
    m.zona s apoyo ids = (G.ver s).zona apoyo ids := by
  simp only [zona, Grafo.zona]
  congr 1
  apply List.map_congr_left
  intro n _
  obtain ⟨e, c, hd⟩ := h.listo_estado s apoyo n hl
  rw [hd, (estado_es_el_del_modelo m G C h s apoyo n e c hd).1]
  rfl

/-! ## Implementaciones tramposas que el contrato descarta -/

/-- El Sostén que dice que todo está firme. -/
def todoFirme : ModuloSosten S :=
  { dependeDe := fun s _ _ => (s, Mirada.de "sosten" { hallado := [], alcance := .parte ["no miré"] })
    dependientes := fun s _ _ => (s, Mirada.de "sosten" { hallado := [], alcance := .parte ["no miré"] })
    estado := fun s _ _ => (s, .sabido .firme false) }

/-- No cumple en cuanto algún nodo, en algún estado, no está firme. -/
theorem todoFirme_no_cumple (G : ModuloGrafo S) (C : ModuloConsulta S Q α) (s : S)
    (apoyo n : Ident) (hn : (G.ver s).estado apoyo n ≠ .firme) :
    ¬ (todoFirme : ModuloSosten S).Cumple G C := by
  intro h
  exact hn (estado_es_el_del_modelo _ G C h s apoyo n .firme false rfl).1.symm

/-- El Sostén que nunca sabe. Nunca miente, y no sirve. -/
def nuncaSabe : ModuloSosten S :=
  { dependeDe := fun s _ _ => (s, Mirada.de "sosten" { hallado := [], alcance := .nada ["no miré"] })
    dependientes := fun s _ _ => (s, Mirada.de "sosten" { hallado := [], alcance := .nada ["no miré"] })
    estado := fun s _ _ => (s, .noSeMiro (Aviso.noMire "sosten" "" "no miré") []) }

/-- No cumple con ningún módulo Consulta que cumpla su contrato: `preparar` deja un estado
    listo, y ahí Sostén tiene que decir el estado. -/
theorem nuncaSabe_no_cumple (G : ModuloGrafo S) (C : ModuloConsulta S Q α) (L : Lenguaje Q α)
    (hC : C.Cumple G L) (s : S) : ¬ (nuncaSabe : ModuloSosten S).Cumple G C := by
  intro h
  obtain ⟨e, c, hd⟩ := h.listo_estado (C.preparar s) 0 0 (hC.preparar_listo s)
  cases hd

/-- El Sostén que dice que nada depende de nada, y que miró todo. No cumple en cuanto algo
    depende de algo. -/
theorem nadaDepende_no_cumple (m : ModuloSosten S) (G : ModuloGrafo S)
    (C : ModuloConsulta S Q α) (s : S) (apoyo a x : Ident)
    (hm : (m.dependientes s apoyo a).2.respuesta = { hallado := [], alcance := .todo })
    (hd : (G.ver s).Depende apoyo x a) : ¬ m.Cumple G C := by
  intro h
  have := (h.dependientes_fiel s apoyo a).todo_es_todo (by rw [hm]) x hd
  rw [hm] at this
  cases this

/-- El Sostén que arregla: al preguntarle el estado aplica una operación. No cumple en cuanto
    esa operación cambia algo. "No arregla nada" (`modulos.md`). -/
theorem arreglar_no_cumple (m : ModuloSosten S) (G : ModuloGrafo S) (C : ModuloConsulta S Q α)
    (hG : G.Cumple) (op : Op) (s : S) (apoyo n : Ident)
    (hp : (m.estado s apoyo n).1 = G.paso s op)
    (hc : ∀ i t, ¬ Grafo.MismoContenido (((G.ver s).con i t).paso op) (G.ver s)) :
    ¬ m.Cumple G C := by
  intro h
  have := h.estado_no_cambia s apoyo n
  obtain ⟨i, t, _, he, _, _⟩ := hG.fiel s op
  rw [hp] at this
  rw [this] at he
  exact hc i t he

/-! ## El contrato se puede cumplir -/

/-- El modelo, visto como Sostén de sí mismo: calcula todo desde el grafo. -/
def referencia : ModuloSosten GrafoBien :=
  { dependeDe := fun g apoyo n =>
      (g, Mirada.de "sosten" { hallado := g.val.dependeDeL apoyo n, alcance := .todo })
    dependientes := fun g apoyo a =>
      (g, Mirada.de "sosten" { hallado := g.val.dependientesL apoyo a, alcance := .todo })
    estado := fun g apoyo n => (g, .sabido (g.val.estado apoyo n) (decide (g.val.caido n))) }

/-- Cumple con cualquier módulo Consulta sobre el mismo estado. -/
theorem referencia_cumple (C : ModuloConsulta GrafoBien Q α) :
    referencia.Cumple ModuloGrafo.referencia C :=
  { dependeDe_no_cambia := fun _ _ _ => rfl
    dependientes_no_cambia := fun _ _ _ => rfl
    estado_no_cambia := fun _ _ _ => rfl
    dependeDe_bien := fun _ _ _ => Mirada.de_bien _ _
    dependientes_bien := fun _ _ _ => Mirada.de_bien _ _
    dependeDe_fiel := fun g apoyo n =>
      ⟨fun k hk => (mem_dependeDeL g.val apoyo n k).mp hk,
       fun _ k hk => (mem_dependeDeL g.val apoyo n k).mpr hk,
       fun p hp => by cases hp⟩
    dependientes_fiel := fun g apoyo a =>
      ⟨fun x hx => (mem_dependientesL g.val apoyo a x).mp hx,
       fun _ x hx => (mem_dependientesL g.val apoyo a x).mpr hx,
       fun p hp => by cases hp⟩
    estado_cierto := fun g apoyo n e c hd => by
      cases hd
      exact ⟨estado_correcto g.val apoyo n, by simp [ModuloGrafo.referencia]⟩
    listo_dependeDe := fun _ _ _ _ => rfl
    listo_dependientes := fun _ _ _ _ => rfl
    listo_estado := fun _ _ _ _ => ⟨_, _, rfl⟩ }

end ModuloSosten

/-! ## Casos concretos

  El ejemplo del README: un párrafo que se apoya en una función. En los tres grafos el nodo 0
  es el tipo de relación "se apoya en", el 1 es el párrafo, el 2 la función y el 3 una prueba.
  La función se retiró ("si borran la función, queda declarado que ya no está").
-/
namespace Ejemplo

def retirada (n : Ident) : Hecho := ⟨.nodo n, .persona "ana", .declarado, 0, .retirado⟩

/-- El párrafo se apoya solo en la función, y la función cayó. -/
def soloLaFuncion : Grafo :=
  { nodos := [2, 1, 0], relaciones := [⟨4, 0, 1, 2⟩], hechos := [retirada 2],
    siguiente := 5, reloj := 5 }

/-- El párrafo se apoya en la función y en una prueba. La función cayó; la prueba no. -/
def conPrueba : Grafo :=
  { nodos := [3, 2, 1, 0], relaciones := [⟨5, 0, 1, 3⟩, ⟨4, 0, 1, 2⟩],
    hechos := [retirada 2], siguiente := 6, reloj := 6 }

/-- Lo mismo, pero la prueba se apoya en la función: no es un apoyo independiente. -/
def pruebaDeLaFuncion : Grafo :=
  { nodos := [3, 2, 1, 0], relaciones := [⟨6, 0, 3, 2⟩, ⟨5, 0, 1, 3⟩, ⟨4, 0, 1, 2⟩],
    hechos := [retirada 2], siguiente := 7, reloj := 7 }

/-- Dos nodos que se apoyan uno en el otro, y nada cayó. -/
def ciclo : Grafo :=
  { nodos := [2, 1, 0], relaciones := [⟨4, 0, 2, 1⟩, ⟨3, 0, 1, 2⟩], hechos := [],
    siguiente := 5, reloj := 5 }

/-- Con un solo apoyo y caído, el párrafo queda suelto. -/
theorem suelto_sin_otro_apoyo : soloLaFuncion.estado 0 1 = .suelto := by decide

/-- Con la prueba en pie, el párrafo queda movido: se sostiene por otro lado. -/
theorem movido_con_prueba : conPrueba.estado 0 1 = .movido := by decide

/-- Si la prueba depende de la misma función, no cuenta como otro apoyo: suelto. -/
theorem suelto_si_la_prueba_depende : pruebaDeLaFuncion.estado 0 1 = .suelto := by decide

/-- Un ciclo sin nada caído queda firme, y aun así no se sostiene: el ciclo no es una base. -/
theorem ciclo_firme_y_sin_base :
    ciclo.estado 0 1 = .firme ∧ ciclo.seSostieneB 0 1 = false := by decide

/-- Sobre el primer grafo, decir que todo está firme no cumple el contrato. -/
theorem soloLaFuncion_bien : soloLaFuncion.Bien := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;>
    simp [soloLaFuncion, retirada, Grafo.existe] <;> omega

theorem todoFirme_falla {Q α : Type} (C : ModuloConsulta GrafoBien Q α) :
    ¬ (ModuloSosten.todoFirme : ModuloSosten GrafoBien).Cumple ModuloGrafo.referencia C :=
  ModuloSosten.todoFirme_no_cumple _ C ⟨soloLaFuncion, soloLaFuncion_bien⟩ 0 1 (by decide)

end Ejemplo

/-!
## Abierto

- **Los estados son una propuesta** (decisiones 1, 2 y 24 de `docs/spec/lean/README.md`).
- **Anclar de nuevo un apoyo** (decisión 3). Este contrato sigue a `Grafo.caido`. Si se decide
  que cada dependiente necesita su propia revisión, cambia esa definición y el contrato queda
  igual.
- **Un ciclo sin base.** Aquí no se sostiene, y no es un error por sí solo: si nada cayó, sus
  nodos están firmes. Falta decidir si debe informarse como hallazgo aunque nada haya caído.
- **Por qué relaciones baja un cambio.** Aquí por un tipo, que se pasa en cada pregunta.
  `modulos.md` dice "las relaciones que lo llevan". Falta decir si son varios tipos, y si se
  declaran como portadores en el grafo.
- **Localidad del estado.** El modelo prueba que un cambio es local para `enDuda`
  (`cambio_es_local`, `cambio_no_arregla`). No está probado para los cuatro estados.
- **Guardar el estado.** Aquí se calcula y no se guarda. Dejarlo como hecho calculado, con un
  `Calculo`, queda fuera del mínimo.
- **Medir.** Cuánto desorden tiene una zona, pesos por tipo de relación y cómo se combina la
  certeza a lo largo de un camino.
- **Reformatear**, y si una prueba que corrió sobre la versión anterior cuenta como apoyo: lo
  decide quien declara la relación y la regla de lectura del ancla; no es de Sostén.
-/

end SldbSpec
