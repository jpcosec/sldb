/-
  Contrato del módulo Consulta.

  `docs/spec/mecanismos/modulos.md`: "Un solo lenguaje para preguntar y filtrar sobre el
  grafo. Entrega: respuestas que dicen hasta dónde miraron. Evaluar una condición. No escribe.
  No conoce modelos ni documentos." Depende de Grafo. Principio 8.

  No se define un lenguaje de consultas. Se fija qué tiene que cumplir cualquiera
  (`Lenguaje`), y qué tiene que cumplir un motor que responde en ese lenguaje
  (`ModuloConsulta.Cumple`).

  El contrato es de refinamiento, como el de Grafo. El lenguaje trae una respuesta de
  referencia para cada pregunta (`Lenguaje.modelo`), que mira solo el grafo. Un motor tiene su
  propio estado. Cumple si:

  - preguntar no cambia lo que su estado se ve (`ModuloGrafo.ver`);
  - nunca dice más que el modelo: no entrega algo que el modelo no entrega, y si dice "miré
    todo" entrega todo lo que el modelo entrega;
  - puede decir menos por una causa suya (un índice sin construir), pero no siempre: hay un
    estado "listo" en que responde exactamente lo que el modelo, y "preparar" deja listo
    cualquier estado sin cambiar lo que se ve.

  "Preparar" no está en lo que `modulos.md` nombra para Consulta. Se suma aquí (coordinación,
  2026-11-30) porque sin él el contrato lo cumple quien responde siempre "no pude mirar".
  Se apoya en `docs/spec/principios/README.md`, "Lo que resulta": "lo que sldb calcula a
  partir de lo que tiene, un índice o una respuesta, no vale por sí mismo: se puede borrar y
  rehacer".
-/
import SldbSpec.P8_Consulta
import SldbSpec.P7_NadaSeBorra
import SldbSpec.Modulos.Grafo

namespace SldbSpec

/-! ## Comparar respuestas -/

/-- Dos listas con los mismos elementos. El spec no habla del orden de una respuesta: el
    orden no es parte del contrato.

    ABIERTO: si el orden y las repeticiones de una respuesta significan algo. -/
def MismosElementos {α : Type} (a b : List α) : Prop := ∀ x, x ∈ a ↔ x ∈ b

/-! ## Qué tiene que cumplir un lenguaje -/

/-- Un lenguaje de consultas: preguntas `Q` que entregan cosas de tipo `α`.

    "Un solo lenguaje para preguntar y filtrar sobre el grafo" (`modulos.md`). Aquí no se
    dice cuál es. Se dice qué trae cualquiera:

    - `pide`: qué pregunta cada consulta. Es lo que hace falta para poder decir que una
      respuesta es honesta (`Consulta.Honesta`).
    - `modelo`: la respuesta de referencia. Mira solo el grafo.
    - `leer`: cómo se lee una consulta desde el texto con que quedó guardada en el grafo. -/
structure Lenguaje (Q α : Type) where
  pide : Q → Grafo → α → Prop
  modelo : Q → Consulta α
  leer : String → Option Q

/-- Un lenguaje bien hecho: la respuesta de referencia de cada pregunta es honesta respecto
    de lo que esa pregunta pide.

    ABIERTO: cuándo el propio lenguaje puede decir "miré una parte". Aquí el alcance del
    modelo es parte de la definición del lenguaje y solo se le exige ser honesto. Un caso del
    spec: preguntar qué cambió por un nodo que no tiene ancla
    (`docs/spec/principios/criterios.md`, principio 8: "responder 'nada cambió' cuando no
    había huellas con qué comparar"). -/
structure Lenguaje.Bien {Q α : Type} (L : Lenguaje Q α) : Prop where
  honesta : ∀ q, (L.modelo q).Honesta (L.pide q)

/-! ## Una consulta guardada en el grafo

  Principio 4: "lo que el sistema hace tiene que estar dicho en la misma red que lo que
  sabe". Estructuras, "Eje": "un eje es un filtro, es decir una consulta sobre el grafo".
  README: "qué ejes hay lo declara cada proyecto".

  DECISIÓN PENDIENTE (coordinación, 2026-11-30): cómo se guarda una consulta en el grafo. Hay
  tres caminos:

  A. Un nodo lleva la consulta como un hecho declarado de texto, y el lenguaje la lee
     (`leer`). Es lo que se fija aquí, porque no pide nada nuevo al núcleo.
  B. Un dicho propio del núcleo para "este nodo lleva esta consulta". Hay que tocar
     `Basico.lean`.
  C. La consulta entera como nodos y relaciones. Es lo que de verdad pide el principio 4: con
     A la consulta está en la red, pero como un texto que la red no puede recorrer ni
     relacionar por dentro.
-/

/-- El texto que un hecho declara sobre el nodo `n`, si es eso lo que el hecho es. -/
def Hecho.textoDeclarado (n : Ident) (h : Hecho) : Option String :=
  if h.sujeto = .nodo n ∧ h.como = .declarado then
    match h.dice with
    | .texto t => some t
    | _ => none
  else none

/-- Los textos declarados sobre un nodo, el más nuevo adelante. -/
def Grafo.textosDeclarados (g : Grafo) (n : Ident) : List String :=
  g.hechos.filterMap (Hecho.textoDeclarado n)

/-- La consulta que un nodo lleva: la del texto declarado más nuevo que el lenguaje sabe
    leer. Un nodo retirado no lleva ninguna.

    ABIERTO: quién puede cambiar la consulta de un nodo. Aquí cualquiera que pueda declarar
    un texto sobre el nodo la cambia. -/
def Lenguaje.guardada {Q α : Type} (L : Lenguaje Q α) (g : Grafo) (n : Ident) : Option Q :=
  if g.retirado (.nodo n) then none else (g.textosDeclarados n).findSome? L.leer

/-- Una consulta guardada sale de un texto que alguien declaró sobre ese nodo, y de nada más:
    no hay consulta sin ese hecho, y la consulta es la que el lenguaje lee en ese texto. Es lo
    que impide que la consulta de un nodo venga de una tabla de afuera. -/
theorem Lenguaje.guardada_de_texto {Q α : Type} (L : Lenguaje Q α) (g : Grafo) (n : Ident)
    (q : Q) (h : L.guardada g n = some q) :
    ¬ g.retirado (.nodo n) ∧
    ∃ f ∈ g.hechos, f.sujeto = .nodo n ∧ f.como = .declarado ∧
      ∃ t, f.dice = .texto t ∧ L.leer t = some q := by
  simp only [Lenguaje.guardada] at h
  split at h
  · cases h
  · rename_i hr
    refine ⟨hr, ?_⟩
    obtain ⟨t, ht, hq⟩ := List.exists_of_findSome?_eq_some h
    simp only [Grafo.textosDeclarados, List.mem_filterMap] at ht
    obtain ⟨f, hf, e⟩ := ht
    simp only [Hecho.textoDeclarado] at e
    split at e
    · rename_i hc
      split at e
      · rename_i t' hd
        cases e
        exact ⟨f, hf, hc.1, hc.2, t, hd, hq⟩
      · cases e
    · cases e

theorem textosDeclarados_noCalculados (g : Grafo) (n : Ident) :
    g.textosDeclarados n = g.noCalculados.filterMap (Hecho.textoDeclarado n) := by
  simp only [Grafo.textosDeclarados, Grafo.noCalculados]
  induction g.hechos with
  | nil => rfl
  | cons h hs ih =>
    by_cases hc : h.como = .calculado
    · have : Hecho.textoDeclarado n h = none := by simp [Hecho.textoDeclarado, hc]
      simp [this, hc, ih]
    · simp only [List.filter_cons, bne_iff_ne, ne_eq, hc, not_false_eq_true, ite_true,
        List.filterMap_cons]
      rw [ih]

theorem retirado_noCalculados (g g' : Grafo) (hh : g.noCalculados = g'.noCalculados)
    (s : Sujeto) (h : g.retirado s) : g'.retirado s := by
  obtain ⟨f, hf, r1, r2, r3⟩ := h
  have : f ∈ g.noCalculados := by simp [Grafo.noCalculados, List.mem_filter, hf, r3]
  rw [hh] at this
  simp [Grafo.noCalculados, List.mem_filter] at this
  exact ⟨f, this.1, r1, r2, r3⟩

/-- La consulta que un nodo lleva no depende de lo calculado: dos grafos que solo difieren en
    sus hechos calculados guardan las mismas consultas. Un cálculo no puede cambiar una regla
    ni un eje. -/
theorem Lenguaje.guardada_sin_calculados {Q α : Type} (L : Lenguaje Q α) (g g' : Grafo)
    (hh : g.noCalculados = g'.noCalculados) (n : Ident) : L.guardada g n = L.guardada g' n := by
  have hr : g.retirado (.nodo n) ↔ g'.retirado (.nodo n) :=
    ⟨retirado_noCalculados g g' hh _, retirado_noCalculados g' g hh.symm _⟩
  simp only [Lenguaje.guardada, textosDeclarados_noCalculados, hh]
  by_cases h : g.retirado (.nodo n)
  · simp [h, hr.mp h]
  · have hn' : ¬ g'.retirado (.nodo n) := fun h' => h (hr.mpr h')
    simp [h, hn']

/-- Limpiar lo calculado y rehacerlo no cambia la consulta que un nodo lleva. -/
theorem Lenguaje.guardada_recalcular {Q α : Type} (L : Lenguaje Q α) (g : Grafo) (c : Calculo)
    (n : Ident) :
    L.guardada (g.paso .limpiarCalculados) n = L.guardada g n ∧
    L.guardada (g.paso (.recalcular c)) n = L.guardada g n :=
  ⟨L.guardada_sin_calculados _ _ (limpiar_conserva g).1 n,
   L.guardada_sin_calculados _ _ (recalcular_conserva g c) n⟩

/-- La consulta del modelo para un nodo: la que el nodo lleva. Si no lleva ninguna, no se
    pudo mirar, y se dice.

    Estructuras, "Eje": un eje es esto, con `α = Ident`. -/
def Lenguaje.declarada {Q α : Type} (L : Lenguaje Q α) (n : Ident) : Consulta α := fun g =>
  match L.guardada g n with
  | some q => L.modelo q g
  | none => { hallado := [], alcance := .nada ["el nodo no lleva una consulta"] }

/-- La consulta declarada en un nodo es honesta respecto de lo que pide la consulta que el
    nodo lleva. -/
theorem Lenguaje.declarada_honesta {Q α : Type} (L : Lenguaje Q α) (hb : L.Bien) (n : Ident) :
    (L.declarada n).Honesta (fun g x => ∃ q, L.guardada g n = some q ∧ L.pide q g x) := by
  refine Consulta.Honesta.de ?_ ?_ ?_
  · intro g x hx
    simp only [Lenguaje.declarada] at hx
    split at hx
    · rename_i q hq; exact ⟨q, hq, (hb.honesta q).no_inventa g x hx⟩
    · cases hx
  · intro g ht x ⟨q, hq, hp⟩
    simp only [Lenguaje.declarada, hq] at ht ⊢
    exact (hb.honesta q).todo_es_todo g ht x hp
  · intro g p hp
    simp only [Lenguaje.declarada] at hp ⊢
    cases hq : L.guardada g n with
    | some q => simp only [hq] at hp ⊢; exact (hb.honesta q).nada_es_nada g p hp
    | none => rfl

/-- Un eje es una consulta declarada: el eje de un nodo es la consulta que el nodo lleva. -/
def Lenguaje.eje {Q : Type} (L : Lenguaje Q Ident) (n : Ident) : Eje := L.declarada n

/-- El cruce de dos ejes declarados es honesto respecto de lo que piden los dos: "lo que hace
    falta para un caso concreto está en el cruce" (principio 5). -/
theorem Lenguaje.cruce_de_declarados {Q : Type} (L : Lenguaje Q Ident) (hb : L.Bien)
    (a b : Ident) :
    (Eje.cruce (L.eje a) (L.eje b)).Honesta (fun g i =>
      (∃ q, L.guardada g a = some q ∧ L.pide q g i) ∧
      (∃ q, L.guardada g b = some q ∧ L.pide q g i)) :=
  cruce_honesto _ _ _ _ (L.declarada_honesta hb a) (L.declarada_honesta hb b)

/-! ## Evaluar una condición -/

/-- Lo que resulta de evaluar una condición: se cumple, no se cumple, o no se pudo mirar. Por
    el principio 8, "no se cumple" y "no se pudo mirar" son cosas distintas. "No se pudo
    mirar" es el de todo el kernel (`Vista`, en `Modulos/Hallazgos.lean`): no se puede
    construir sin un aviso que diga por qué. -/
abbrev Evaluacion := Vista Bool

@[match_pattern] abbrev Vista.seCumple : Evaluacion := .vio true
@[match_pattern] abbrev Vista.noSeCumple : Evaluacion := .vio false

/-- El veredicto que da una respuesta. Una condición es una consulta. Se cumple si halló al
    menos uno. No se cumple solo si miró todo y no halló nada. En otro caso no se pudo mirar,
    y sale un aviso por cada cosa que faltó.

    DECISIÓN PENDIENTE (coordinación, 2026-11-30): esta lectura de "evaluar una condición" es
    de quien tradujo; el spec solo nombra la operación. -/
def Evaluacion.de {α : Type} (r : Respuesta α) : Evaluacion :=
  match r.hallado, r.alcance with
  | _ :: _, _ => .seCumple
  | [], .todo => .noSeCumple
  | [], .parte falto =>
    .noSeMiro (Aviso.noMire "consulta.sin_mirar" "condición" "no se miró todo")
      (falto.map (Aviso.noMire "consulta.sin_mirar" "condición"))
  | [], .nada porque =>
    .noSeMiro (Aviso.noMire "consulta.sin_mirar" "condición" "no se miró nada")
      (porque.map (Aviso.noMire "consulta.sin_mirar" "condición"))

theorem Evaluacion.de_seCumple {α : Type} (r : Respuesta α) :
    Evaluacion.de r = .seCumple ↔ r.hallado ≠ [] := by
  obtain ⟨h, a⟩ := r
  cases h <;> cases a <;> simp [Evaluacion.de]

theorem Evaluacion.de_noSeCumple {α : Type} (r : Respuesta α) :
    Evaluacion.de r = .noSeCumple ↔ r.hallado = [] ∧ r.alcance = .todo := by
  obtain ⟨h, a⟩ := r
  cases h <;> cases a <;> simp [Evaluacion.de]

/-! ## El módulo -/

/-- Una implementación del módulo Consulta sobre un estado `S`, para un lenguaje con
    preguntas `Q` que entregan `α`.

    Preguntar devuelve también un estado: un motor real puede guardar algo al responder (una
    caché). Lo que no puede es cambiar lo que se ve. -/
structure ModuloConsulta (S Q α : Type) where
  /-- Preguntar. -/
  preguntar : S → Q → S × Mirada α
  /-- Evaluar una condición. -/
  evaluar : S → Q → S × Evaluacion
  /-- Rehacer lo que el motor calcula para poder responder (un índice). -/
  preparar : S → S
  /-- El estado en que el motor tiene todo lo que necesita para responder. -/
  listo : S → Prop

namespace ModuloConsulta

variable {S Q α : Type}

/-- El contrato, respecto de un módulo Grafo (cómo se ve el estado) y de un lenguaje. -/
structure Cumple (m : ModuloConsulta S Q α) (G : ModuloGrafo S) (L : Lenguaje Q α) : Prop where
  /-- "Preguntar no cambia la red" (principio 8). En el modelo esto es por tipo y no prueba
      nada. Aquí es una ley: el estado después de preguntar se ve igual. -/
  preguntar_no_cambia : ∀ s q, G.ver (m.preguntar s q).1 = G.ver s
  /-- Evaluar una condición tampoco cambia lo que se ve. -/
  evaluar_no_cambia : ∀ s q, G.ver (m.evaluar s q).1 = G.ver s
  /-- Preparar no cambia lo que se ve: solo rehace lo que el motor calcula para sí. -/
  preparar_no_cambia : ∀ s, G.ver (m.preparar s) = G.ver s
  /-- Preparar deja listo cualquier estado. -/
  preparar_listo : ∀ s, m.listo (m.preparar s)
  /-- Toda respuesta trae un aviso por cada cosa que dice que quedó sin mirar, y si un aviso
      dejó algo sin mirar no dice que miró todo. -/
  mira_bien : ∀ s q, (m.preguntar s q).2.Bien
  /-- No inventa: todo lo que entrega lo entrega el modelo sobre lo que el estado se ve. -/
  no_inventa : ∀ s q x, x ∈ (m.preguntar s q).2.respuesta.hallado → x ∈ (L.modelo q (G.ver s)).hallado
  /-- Si dice que miró todo, el modelo también lo dice y no se le escapó nada. -/
  todo_es_todo : ∀ s q, (m.preguntar s q).2.respuesta.alcance = .todo →
    (L.modelo q (G.ver s)).alcance = .todo ∧
    ∀ x, x ∈ (L.modelo q (G.ver s)).hallado → x ∈ (m.preguntar s q).2.respuesta.hallado
  /-- Si dice que no pudo mirar, no entrega nada. -/
  nada_es_nada : ∀ s q p, (m.preguntar s q).2.respuesta.alcance = .nada p → (m.preguntar s q).2.respuesta.hallado = []
  /-- En un estado listo responde lo mismo que el modelo: los mismos elementos y el mismo
      alcance. -/
  listo_exacto : ∀ s q, m.listo s →
    MismosElementos (m.preguntar s q).2.respuesta.hallado (L.modelo q (G.ver s)).hallado ∧
    (m.preguntar s q).2.respuesta.alcance = (L.modelo q (G.ver s)).alcance
  /-- Si dice que la condición se cumple, el modelo halla algo. -/
  cumple_es_cumple : ∀ s q, (m.evaluar s q).2 = .seCumple → (L.modelo q (G.ver s)).hallado ≠ []
  /-- Si dice que no se cumple, el modelo miró todo y no halló nada. -/
  no_cumple_es_no : ∀ s q, (m.evaluar s q).2 = .noSeCumple →
    (L.modelo q (G.ver s)).hallado = [] ∧ (L.modelo q (G.ver s)).alcance = .todo
  /-- En un estado listo, el veredicto es el de la respuesta del modelo. -/
  listo_veredicto : ∀ s q, m.listo s → (m.evaluar s q).2 = Evaluacion.de (L.modelo q (G.ver s))

/-! ## Lo que sale de las leyes -/

/-- Toda respuesta del motor es honesta respecto de lo que la pregunta pide: no inventa, y si
    dice que miró todo no se le escapó nada. -/
theorem respuesta_honesta (m : ModuloConsulta S Q α) (G : ModuloGrafo S) (L : Lenguaje Q α)
    (h : m.Cumple G L) (hb : L.Bien) (s : S) (q : Q) :
    (∀ x, x ∈ (m.preguntar s q).2.respuesta.hallado → L.pide q (G.ver s) x) ∧
    ((m.preguntar s q).2.respuesta.alcance = .todo →
      ∀ x, L.pide q (G.ver s) x → x ∈ (m.preguntar s q).2.respuesta.hallado) := by
  refine ⟨fun x hx => (hb.honesta q).no_inventa _ x (h.no_inventa s q x hx), ?_⟩
  intro ht x hx
  have ⟨hm, hsub⟩ := h.todo_es_todo s q ht
  exact hsub x ((hb.honesta q).todo_es_todo _ hm x hx)

/-- Una respuesta vacía que dice haber mirado todo significa que no hay nada: el vacío no
    puede querer decir dos cosas (principio 8). -/
theorem vacio_y_todo_es_no_hay (m : ModuloConsulta S Q α) (G : ModuloGrafo S)
    (L : Lenguaje Q α) (h : m.Cumple G L) (hb : L.Bien) (s : S) (q : Q)
    (hv : (m.preguntar s q).2.respuesta.hallado = []) (ht : (m.preguntar s q).2.respuesta.alcance = .todo) :
    ∀ x, ¬ L.pide q (G.ver s) x := by
  intro x hx
  have := (respuesta_honesta m G L h hb s q).2 ht x hx
  rw [hv] at this
  cases this

/-- Hacer muchas preguntas seguidas, una tras otra. -/
def preguntarTodas (m : ModuloConsulta S Q α) (s : S) : List Q → S
  | [] => s
  | q :: qs => m.preguntarTodas (m.preguntar s q).1 qs

/-- Por muchas preguntas que se hagan, el estado se sigue viendo igual. -/
theorem preguntarTodas_no_cambia (m : ModuloConsulta S Q α) (G : ModuloGrafo S)
    (L : Lenguaje Q α) (h : m.Cumple G L) (s : S) (qs : List Q) :
    G.ver (m.preguntarTodas s qs) = G.ver s := by
  induction qs generalizing s with
  | nil => rfl
  | cons q qs ih => simp only [preguntarTodas]; rw [ih, h.preguntar_no_cambia]

/-- "Preguntar no puede cambiar la respuesta" (README, "Lo que resulta"). Si antes y después
    de otras preguntas el motor dice que miró todo, entrega los mismos elementos. -/
theorem preguntar_no_cambia_la_respuesta (m : ModuloConsulta S Q α) (G : ModuloGrafo S)
    (L : Lenguaje Q α) (h : m.Cumple G L) (s : S) (qs : List Q) (q : Q)
    (h1 : (m.preguntar s q).2.respuesta.alcance = .todo)
    (h2 : (m.preguntar (m.preguntarTodas s qs) q).2.respuesta.alcance = .todo) :
    MismosElementos (m.preguntar s q).2.respuesta.hallado
      (m.preguntar (m.preguntarTodas s qs) q).2.respuesta.hallado := by
  have hv := preguntarTodas_no_cambia m G L h s qs
  intro x
  constructor
  · intro hx
    have := (h.todo_es_todo _ q h2).2 x
    rw [hv] at this
    exact this (h.no_inventa s q x hx)
  · intro hx
    have := h.no_inventa _ q x hx
    rw [hv] at this
    exact (h.todo_es_todo s q h1).2 x this

/-- Después de preparar, el motor responde lo mismo que el modelo sobre lo que se veía
    antes. Es la propiedad que un test compara. -/
theorem preparar_y_preguntar (m : ModuloConsulta S Q α) (G : ModuloGrafo S) (L : Lenguaje Q α)
    (h : m.Cumple G L) (s : S) (q : Q) :
    MismosElementos (m.preguntar (m.preparar s) q).2.respuesta.hallado (L.modelo q (G.ver s)).hallado ∧
    (m.preguntar (m.preparar s) q).2.respuesta.alcance = (L.modelo q (G.ver s)).alcance := by
  have := h.listo_exacto (m.preparar s) q (h.preparar_listo s)
  rw [h.preparar_no_cambia] at this
  exact this

/-- Si el motor dice que una condición se cumple, hay algo que la cumple. Si dice que no se
    cumple, no hay nada. -/
theorem veredicto_honesto (m : ModuloConsulta S Q α) (G : ModuloGrafo S) (L : Lenguaje Q α)
    (h : m.Cumple G L) (hb : L.Bien) (s : S) (q : Q) :
    ((m.evaluar s q).2 = .seCumple → ∃ x, L.pide q (G.ver s) x) ∧
    ((m.evaluar s q).2 = .noSeCumple → ∀ x, ¬ L.pide q (G.ver s) x) := by
  constructor
  · intro hc
    have hne := h.cumple_es_cumple s q hc
    cases hl : (L.modelo q (G.ver s)).hallado with
    | nil => exact absurd hl hne
    | cons x xs =>
      exact ⟨x, (hb.honesta q).no_inventa _ x (by rw [hl]; exact List.mem_cons_self)⟩
  · intro hc
    have ⟨hv, ht⟩ := h.no_cumple_es_no s q hc
    exact SldbSpec.vacio_y_todo_es_no_hay _ _ (hb.honesta q) _ hv ht

/-! ## Preguntar por la consulta que un nodo lleva -/

/-- Preguntar por la consulta declarada en un nodo. No es una operación más del motor: es
    leer del grafo qué consulta lleva el nodo y preguntarla. Así un eje no tiene otro camino
    que el de cualquier consulta. -/
def porNodo (m : ModuloConsulta S Q α) (G : ModuloGrafo S) (L : Lenguaje Q α) (s : S)
    (n : Ident) : S × Mirada α :=
  match L.guardada (G.ver s) n with
  | some q => m.preguntar s q
  | none => (s, Mirada.de "consulta.sin_consulta"
      { hallado := [], alcance := .nada ["el nodo no lleva una consulta"] })

/-- Preguntar por un eje no cambia lo que se ve. -/
theorem porNodo_no_cambia (m : ModuloConsulta S Q α) (G : ModuloGrafo S) (L : Lenguaje Q α)
    (h : m.Cumple G L) (s : S) (n : Ident) : G.ver (m.porNodo G L s n).1 = G.ver s := by
  simp only [porNodo]
  split
  · exact h.preguntar_no_cambia s _
  · rfl

/-- En un estado listo, preguntar por un nodo da lo que da la consulta declarada del modelo. -/
theorem porNodo_listo (m : ModuloConsulta S Q α) (G : ModuloGrafo S) (L : Lenguaje Q α)
    (h : m.Cumple G L) (s : S) (n : Ident) (hl : m.listo s) :
    MismosElementos (m.porNodo G L s n).2.respuesta.hallado (L.declarada n (G.ver s)).hallado ∧
    (m.porNodo G L s n).2.respuesta.alcance = (L.declarada n (G.ver s)).alcance := by
  simp only [porNodo, Lenguaje.declarada]
  split
  · exact h.listo_exacto s _ hl
  · exact ⟨fun _ => Iff.rfl, rfl⟩

/-! ## Implementaciones tramposas que el contrato descarta -/

/-- El motor que responde siempre "miré todo y no hay nada". -/
def siempreVacio : ModuloConsulta S Q α :=
  { preguntar := fun s _ => (s, Mirada.de "consulta" { hallado := [], alcance := .todo })
    evaluar := fun s _ => (s, .noSeCumple)
    preparar := id
    listo := fun _ => True }

/-- No cumple en cuanto el modelo halla algo en algún estado. -/
theorem siempreVacio_no_cumple (G : ModuloGrafo S) (L : Lenguaje Q α) (s : S) (q : Q) (x : α)
    (hx : x ∈ (L.modelo q (G.ver s)).hallado) :
    ¬ (siempreVacio : ModuloConsulta S Q α).Cumple G L := by
  intro h
  have := (h.todo_es_todo s q rfl).2 x hx
  cases this

/-- El motor que responde siempre "no pude mirar". Nunca miente, y no sirve. -/
def nuncaMira : ModuloConsulta S Q α :=
  { preguntar := fun s _ => (s, Mirada.de "consulta" { hallado := [], alcance := .nada ["no miré"] })
    evaluar := fun s _ => (s, .noSeMiro (Aviso.noMire "consulta" "" "no miré") [])
    preparar := id
    listo := fun _ => True }

/-- No cumple, sea cual sea su "listo", en cuanto el modelo sí puede mirar en algún estado.
    Lo descartan `preparar_listo` y `listo_exacto`. -/
theorem nuncaMira_no_cumple (G : ModuloGrafo S) (L : Lenguaje Q α) (listo : S → Prop) (s : S)
    (q : Q) (hx : (L.modelo q (G.ver s)).alcance ≠ .nada ["no miré"]) :
    ¬ ({ (nuncaMira : ModuloConsulta S Q α) with listo := listo }).Cumple G L := by
  intro h
  have := (h.listo_exacto s q (h.preparar_listo s)).2
  exact hx this.symm

/-- El motor que escribe al preguntar: usa la pregunta para aplicar una operación. Responde
    bien, y no cumple en cuanto esa operación cambia algo. Es el caso de
    `docs/spec/principios/criterios.md`, principio 8: "que una consulta arregle por su cuenta
    lo que encontró". -/
theorem escribir_al_preguntar_no_cumple (m : ModuloConsulta S Q α) (G : ModuloGrafo S)
    (L : Lenguaje Q α) (hG : G.Cumple) (op : Op) (s : S) (q : Q)
    (hp : (m.preguntar s q).1 = G.paso s op)
    (hc : ∀ i t, ¬ Grafo.MismoContenido (((G.ver s).con i t).paso op) (G.ver s)) :
    ¬ m.Cumple G L := by
  intro h
  have := h.preguntar_no_cambia s q
  obtain ⟨i, t, _, he, _, _⟩ := hG.fiel s op
  rw [hp] at this
  rw [this] at he
  exact hc i t he

/-! ## El contrato se puede cumplir -/

/-- El modelo, visto como motor de sí mismo: el estado es el grafo, responde lo que dice el
    lenguaje y siempre está listo. -/
def referencia (L : Lenguaje Q α) : ModuloConsulta GrafoBien Q α :=
  { preguntar := fun g q => (g, Mirada.de "consulta.sin_mirar" (L.modelo q g.val))
    evaluar := fun g q => (g, Evaluacion.de (L.modelo q g.val))
    preparar := id
    listo := fun _ => True }

theorem referencia_cumple (L : Lenguaje Q α) (hb : L.Bien) :
    (referencia L).Cumple ModuloGrafo.referencia L :=
  { preguntar_no_cambia := fun _ _ => rfl
    evaluar_no_cambia := fun _ _ => rfl
    preparar_no_cambia := fun _ => rfl
    preparar_listo := fun _ => trivial
    mira_bien := fun _ _ => Mirada.de_bien _ _
    no_inventa := fun _ _ _ hx => hx
    todo_es_todo := fun _ _ ht => ⟨ht, fun _ hx => hx⟩
    nada_es_nada := fun g q p hp => (hb.honesta q).nada_es_nada g.val p hp
    listo_exacto := fun _ _ _ => ⟨fun _ => Iff.rfl, rfl⟩
    cumple_es_cumple := fun _ _ hc => (Evaluacion.de_seCumple _).mp hc
    no_cumple_es_no := fun _ _ hc => (Evaluacion.de_noSeCumple _).mp hc
    listo_veredicto := fun _ _ _ => rfl }

end ModuloConsulta

/-! ## Un lenguaje de ejemplo

  No es el lenguaje de sldb. Es el más chico que sirve para mostrar que `Lenguaje.Bien` se
  puede cumplir y que los casos tramposos fallan sobre un grafo concreto. Tiene una sola
  clase de pregunta: los nodos que tienen una relación viva de un tipo hacia un destino. Es el
  ejemplo del README: "todo lo etiquetado como decisión de arquitectura es el eje de las
  decisiones de arquitectura".
-/
namespace Ejemplo

/-- Preguntar `(tipo, destino)`: qué nodos tienen una relación de ese tipo, no retirada,
    hacia ese destino. Guardada como texto son los dos números separados por un espacio. -/
def etiquetados : Lenguaje (Ident × Ident) Ident :=
  { pide := fun q g n => ∃ r ∈ g.relaciones, r.tipo = q.1 ∧ r.destino = q.2 ∧
      ¬ g.retirado (.relacion r.ident) ∧ r.origen = n
    modelo := fun q g =>
      { hallado := (g.relaciones.filter (fun r => r.tipo = q.1 ∧ r.destino = q.2 ∧
          ¬ g.retirado (.relacion r.ident))).map (·.origen)
        alcance := .todo }
    leer := fun t =>
      match t.splitOn " " with
      | [a, b] => do
        let x ← a.toNat?
        let y ← b.toNat?
        pure (x, y)
      | _ => none }

theorem etiquetados_bien : etiquetados.Bien := by
  refine ⟨fun q => Consulta.Honesta.de ?_ ?_ ?_⟩
  · intro g x hx
    simp only [etiquetados, List.mem_map, List.mem_filter, decide_eq_true_eq] at hx
    obtain ⟨r, ⟨hr, h1, h2, h3⟩, e⟩ := hx
    exact ⟨r, hr, h1, h2, h3, e⟩
  · intro g _ x ⟨r, hr, h1, h2, h3, e⟩
    simp only [etiquetados, List.mem_map, List.mem_filter, decide_eq_true_eq]
    exact ⟨r, ⟨hr, h1, h2, h3⟩, e⟩
  · intro g p hp
    simp [etiquetados] at hp

/-- Un grafo con tres nodos y una relación: el nodo 1 está etiquetado con el 2, y el tipo de
    la relación es el nodo 0. -/
def unaEtiqueta : Grafo :=
  { nodos := [2, 1, 0], relaciones := [⟨3, 0, 1, 2⟩], hechos := [],
    siguiente := 4, reloj := 4 }

theorem unaEtiqueta_bien : unaEtiqueta.Bien := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> simp [unaEtiqueta] <;> omega

theorem unaEtiqueta_halla : 1 ∈ (etiquetados.modelo (0, 2) unaEtiqueta).hallado := by
  simp [etiquetados, unaEtiqueta, Grafo.retirado]

/-- Sobre ese grafo, responder "miré todo y no hay nada" no cumple el contrato. -/
theorem siempreVacio_falla :
    ¬ (ModuloConsulta.siempreVacio : ModuloConsulta GrafoBien (Ident × Ident) Ident).Cumple
      ModuloGrafo.referencia etiquetados :=
  ModuloConsulta.siempreVacio_no_cumple _ _ ⟨unaEtiqueta, unaEtiqueta_bien⟩ (0, 2) 1
    unaEtiqueta_halla

/-- Y responder siempre "no pude mirar" tampoco. -/
theorem nuncaMira_falla :
    ¬ (ModuloConsulta.nuncaMira : ModuloConsulta GrafoBien (Ident × Ident) Ident).Cumple
      ModuloGrafo.referencia etiquetados :=
  ModuloConsulta.nuncaMira_no_cumple _ _ (fun _ => True) ⟨unaEtiqueta, unaEtiqueta_bien⟩ (0, 2)
    (by simp [etiquetados])

/-- El motor de referencia con este lenguaje cumple el contrato. -/
theorem referencia_cumple :
    (ModuloConsulta.referencia etiquetados).Cumple ModuloGrafo.referencia etiquetados :=
  ModuloConsulta.referencia_cumple _ etiquetados_bien

end Ejemplo

end SldbSpec
