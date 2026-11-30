/-
  Contrato del módulo Acción.

  `docs/spec/mecanismos/modulos.md`: "Hace algo cuando algo ocurre, con una condición y con
  autor. Entrega: sin definir (`abiertos/hooks.md`)." Depende de Consulta y Sostén.
  Principio 4.

  Casi todo está sin definir. Este archivo fija el mínimo que el principio 4 ya dice, y deja
  marcado lo demás:

  - la regla es un nodo, y lo que hace se lee del grafo: su condición es una consulta guardada
    en el nodo (`Lenguaje.guardada`, `Modulos/Consulta.lean`). Quien pide ejecutarla solo la
    nombra;
  - la condición la evalúa Consulta;
  - lo que deja es un hecho con autor: una propuesta firmada por quien creó la regla
    (`actuar_autor`);
  - preguntar no dispara nada.

  Depende de Sostén por una sola razón: una condición puede preguntar por el estado de un
  nodo ("si quedó suelto, proponer que se revise"). Hay un ejemplo al final.

  "Una regla actúa" es de Acción, no de Grafo. Antes era una operación del modelo del grafo
  (`OpSuma.actuar`, en `P4_Accion.lean`). Ahora se define aquí, sobre operaciones de Grafo:
  leer quién creó la regla, comprobar que no está retirada, y `decir` una propuesta con ese
  autor (`Grafo.actuar`).

  El contrato tiene una sola operación: ejecutar una regla ahora. Qué la dispara sola, las
  compuertas, correr antes o después de una escritura y rechazarla están en "Abierto".
-/
import SldbSpec.Modulos.Grafo
import SldbSpec.Modulos.Consulta
import SldbSpec.Modulos.Sosten

namespace SldbSpec

/-! ## Una regla actúa

  "Lo que el sistema hace está dicho en la misma red: una regla es un nodo como los demás, con
  autor." (`docs/spec/principios/fundamentos.md`, principio 4)
-/

/-- Una regla es un nodo: se crea como cualquier otro, y quien la creó queda dicho. -/
theorem regla_es_nodo (g : Grafo) (au : Autor) (hau : au.esCalculo = false) :
    let g' := g.paso (.suma (.crearNodo au))
    g.siguiente ∈ g'.nodos ∧
    (⟨.nodo g.siguiente, au, .declarado, g.reloj, .existe⟩ : Hecho) ∈ g'.hechos := by
  simp [Grafo.paso, Grafo.aplicar, OpSuma.delta, hau]

/-- Una regla actúa: deja una propuesta sobre un sujeto, firmada por quien creó la regla. Es
    una secuencia de operaciones de Grafo: leer el creador, comprobar que la regla no está
    retirada y `decir` como propuesta con ese autor. Si la regla no tiene creador, está
    retirada o el sujeto no existe, no hace nada.

    DECISIÓN PENDIENTE (5 de `README.md`): lo único que una regla hace aquí es proponer. Que
    una regla pueda declarar, es decir corregir sola, es de JP. -/
def Grafo.actuar (g : Grafo) (regla : Ident) (s : Sujeto) (t : String) : Grafo :=
  match g.creador regla with
  | none => g
  | some au => if g.retirado (.nodo regla) then g else g.paso (.suma (.decir au s true t))

/-- Lo que deja una regla al actuar: nada, o una propuesta firmada por quien creó la regla.
    Y no hace nada solo cuando no podía. -/
theorem actuar_casos (g : Grafo) (regla : Ident) (s : Sujeto) (t : String) :
    (g.actuar regla s t = g ∧
      ¬ ∃ au, g.creador regla = some au ∧ g.existe s ∧ ¬ g.retirado (.nodo regla)) ∨
    ∃ au, g.creador regla = some au ∧ g.existe s ∧ ¬ g.retirado (.nodo regla) ∧
      g.actuar regla s t = g.aplicar { hechos := [⟨s, au, .propuesto, g.reloj, .texto t⟩] } := by
  simp only [Grafo.actuar]
  cases hc : g.creador regla with
  | none => exact Or.inl ⟨rfl, by simp⟩
  | some au =>
    by_cases hr : g.retirado (.nodo regla)
    · exact Or.inl ⟨by simp [hr], by simp [hr]⟩
    · by_cases hex : g.existe s
      · exact Or.inr ⟨au, rfl, hex, hr, by simp [hr, Grafo.paso, OpSuma.delta, hex]⟩
      · exact Or.inl ⟨by simp [hr, Grafo.paso, OpSuma.delta, hex, Delta.nada], by simp [hex]⟩

/-- Toda acción tiene autor, y es quien creó la regla. Lo que deja es una propuesta. -/
theorem actuar_autor (g : Grafo) (regla : Ident) (s : Sujeto) (t : String) (h : Hecho)
    (hh : h ∈ (g.actuar regla s t).hechos) (hn : h ∉ g.hechos) :
    g.creador regla = some h.autor ∧ h.como = .propuesto ∧ h.sujeto = s := by
  rcases actuar_casos g regla s t with ⟨e, _⟩ | ⟨au, hc, _, _, e⟩ <;> rw [e] at hh
  · exact absurd hh hn
  · simp [Grafo.aplicar] at hh
    rcases hh with hh | hh
    · subst hh; exact ⟨hc, rfl, rfl⟩
    · exact absurd hh hn

/-- Una regla que nadie creó no actúa: el grafo queda igual. -/
theorem sin_autor_no_actua (g : Grafo) (regla : Ident) (s : Sujeto) (t : String)
    (hc : g.creador regla = none) : g.actuar regla s t = g := by
  simp [Grafo.actuar, hc]

/-- Una regla retirada deja de actuar: el grafo queda igual. Lo que propuso antes sigue ahí.

    DECISIÓN PENDIENTE: el principio 4 dice que una acción "se sostiene o cae como los demás
    (principio 7)". Falta decir si lo que una regla dejó dicho queda en duda cuando la regla
    se retira. Para eso el hecho tendría que decir qué regla lo produjo, y hoy no lo dice. -/
theorem retirada_no_actua (g : Grafo) (regla : Ident) (s : Sujeto) (t : String)
    (hr : g.retirado (.nodo regla)) : g.actuar regla s t = g := by
  simp only [Grafo.actuar]
  cases g.creador regla <;> simp [hr]

/-- Actuar conserva un grafo bien formado: es un paso de Grafo, o nada. -/
theorem actuar_bien (g : Grafo) (b : g.Bien) (regla : Ident) (s : Sujeto) (t : String) :
    (g.actuar regla s t).Bien := by
  simp only [Grafo.actuar]
  split
  · exact b
  · split
    · exact b
    · exact paso_bien _ b _

/-! ## Qué lleva una regla

  DECISIÓN PENDIENTE (número 16 de `docs/spec/lean/README.md`): qué hace de un nodo una regla.
  Aquí, que lleve una consulta guardada. Es el mínimo para que la condición no sea una función
  de afuera, con el mismo límite que tiene toda consulta guardada como texto
  (`Modulos/Consulta.lean`): el principio 4 pide de verdad que la regla esté en la red como
  nodos y relaciones.
-/

/-- Un lenguaje de reglas: un lenguaje de consultas que hallan sujetos, y qué propone la
    regla sobre cada uno. Las dos cosas salen de lo que el nodo de la regla lleva guardado. -/
structure LenguajeReglas (Q : Type) where
  /-- La condición: una consulta que entrega sobre qué hay que actuar. -/
  consulta : Lenguaje Q Sujeto
  /-- Lo que la regla propone sobre cada cosa que su condición halla. -/
  dice : Q → String

/-- Actuar con una regla sobre una lista de sujetos: un `actuar` por cada uno. -/
def Grafo.actuarSobre (g : Grafo) (regla : Ident) (t : String) : List Sujeto → Grafo
  | [] => g
  | s :: ss => (g.actuar regla s t).actuarSobre regla t ss

theorem actuarSobre_bien (g : Grafo) (b : g.Bien) (regla : Ident) (t : String)
    (ss : List Sujeto) : (g.actuarSobre regla t ss).Bien := by
  induction ss generalizing g with
  | nil => exact b
  | cons s ss ih => exact ih _ (actuar_bien g b regla s t)

/-- Ejecutar una regla en el modelo: leer del grafo la consulta que el nodo lleva, preguntarla,
    y actuar sobre cada cosa que halla.

    DECISIÓN PENDIENTE (coordinación, 2026-11-30): sobre qué actúa una regla. Aquí, sobre cada
    cosa que su condición halla; es lo que hace una regla que comprueba, que deja un hallazgo
    por caso. La otra opción es un sujeto fijo escrito en la regla. El spec no lo dice.

    Si la condición no halla nada, o no se pudo mirar, no actúa. -/
def LenguajeReglas.ejecutar {Q : Type} (R : LenguajeReglas Q) (g : Grafo) (regla : Ident) :
    Grafo :=
  match R.consulta.guardada g regla with
  | none => g
  | some q => g.actuarSobre regla (R.dice q) (R.consulta.modelo q g).hallado

theorem LenguajeReglas.ejecutar_bien {Q : Type} (R : LenguajeReglas Q) (g : Grafo) (b : g.Bien)
    (regla : Ident) : (R.ejecutar g regla).Bien := by
  simp only [LenguajeReglas.ejecutar]
  split
  · exact b
  · exact actuarSobre_bien g b _ _ _

/-- Cómo termina ejecutar una regla, en el modelo. Una de las tres maneras del vocabulario
    base:
    - no se hizo, con su aviso: el nodo no lleva una regla (o está retirada); la condición no
      se pudo mirar entera y no halló nada; o la regla no tiene quién la creó;
    - no hacía falta: la condición miró todo y no halló nada;
    - se hizo: en otro caso. -/
def LenguajeReglas.reporta {Q : Type} (R : LenguajeReglas Q) (g : Grafo) (regla : Ident) :
    Reporte :=
  match R.consulta.guardada g regla with
  | none => .noSeHizo (Aviso.de "accion.sin_regla" "regla"
      "no se ejecutó: el nodo no lleva una regla, o la regla está retirada" .adentro)
  | some q =>
    if (R.consulta.modelo q g).hallado = [] then
      if (R.consulta.modelo q g).alcance = .todo then .noHaciaFalta
      else .noSeHizo (Aviso.noMire "accion.condicion" "regla" "la condición de la regla")
    else if g.creador regla = none then
      .noSeHizo (Aviso.de "accion.sin_creador" "regla"
        "no se ejecutó: la regla no tiene quién la creó" .adentro)
    else .hecho

theorem LenguajeReglas.reporta_bien {Q : Type} (R : LenguajeReglas Q) (g : Grafo)
    (regla : Ident) : (R.reporta g regla).Bien := by
  simp only [LenguajeReglas.reporta]
  split
  · exact Reporte.noSeHizo_bien _ (by decide)
  · split
    · split
      · exact Reporte.noHaciaFalta_bien
      · exact Reporte.noSeHizo_bien _ (texto_lleno _ _ (by decide))
    · split
      · exact Reporte.noSeHizo_bien _ (by decide)
      · exact Reporte.hecho_bien

/-- Sin creador, actuar sobre cualquier lista no hace nada. -/
theorem actuarSobre_sin_creador (g : Grafo) (regla : Ident) (t : String) (ss : List Sujeto)
    (hc : g.creador regla = none) : g.actuarSobre regla t ss = g := by
  induction ss with
  | nil => rfl
  | cons s ss ih => simp only [Grafo.actuarSobre]; rw [sin_autor_no_actua g regla s t hc]; exact ih

/-- En el modelo, una regla que no reporta "se hizo" deja el grafo exactamente igual. -/
theorem LenguajeReglas.callado_no_cambia {Q : Type} (R : LenguajeReglas Q) (g : Grafo)
    (regla : Ident) (h : (R.reporta g regla).resultado ≠ .seHizo) : R.ejecutar g regla = g := by
  simp only [LenguajeReglas.reporta, LenguajeReglas.ejecutar] at h ⊢
  split
  · rfl
  · rename_i q hq
    simp only [hq] at h
    by_cases hv : (R.consulta.modelo q g).hallado = []
    · rw [hv]; rfl
    · simp only [hv, ite_false] at h
      by_cases hc : g.creador regla = none
      · exact actuarSobre_sin_creador g regla _ _ hc
      · simp [hc, Reporte.hecho] at h

/-! ## Qué le hace al grafo una regla que actúa -/

theorem existe_de {g g' : Grafo} (hn : g'.nodos = g.nodos) (hr : g'.relaciones = g.relaciones)
    (s : Sujeto) : g'.existe s ↔ g.existe s := by
  cases s <;> simp [Grafo.existe, hn, hr]

/-- Lo único que pasó entre `g` y `g'` es que la regla propuso `t` sobre algunos de los
    sujetos de `ss`: sobre todos aquellos en que podía. -/
structure SoloPropuso (g g' : Grafo) (regla : Ident) (t : String) (ss : List Sujeto) : Prop where
  nodos : g'.nodos = g.nodos
  relaciones : g'.relaciones = g.relaciones
  anclas : g'.anclas = g.anclas
  creador : ∀ n, g'.creador n = g.creador n
  retirado : ∀ s, g'.retirado s ↔ g.retirado s
  hechos : ∃ nuevos, g'.hechos = nuevos ++ g.hechos ∧
    (∀ h ∈ nuevos, h.sujeto ∈ ss ∧ h.como = .propuesto ∧ h.dice = .texto t ∧
      g.creador regla = some h.autor) ∧
    (∀ x ∈ ss, (∃ au, g.creador regla = some au) → g.existe x → ¬ g.retirado (.nodo regla) →
      ∃ h ∈ nuevos, h.sujeto = x)

theorem SoloPropuso.nada (g : Grafo) (regla : Ident) (t : String) :
    SoloPropuso g g regla t [] :=
  ⟨rfl, rfl, rfl, fun _ => rfl, fun _ => Iff.rfl,
   ⟨[], rfl, (fun _ h => absurd h List.not_mem_nil), (fun _ h => absurd h List.not_mem_nil)⟩⟩

theorem SoloPropuso.trans {g g1 g2 : Grafo} {regla : Ident} {t : String} {a b : List Sujeto}
    (h1 : SoloPropuso g g1 regla t a) (h2 : SoloPropuso g1 g2 regla t b) :
    SoloPropuso g g2 regla t (a ++ b) := by
  obtain ⟨n1, e1, p1, q1⟩ := h1.hechos
  obtain ⟨n2, e2, p2, q2⟩ := h2.hechos
  refine ⟨h2.nodos.trans h1.nodos, h2.relaciones.trans h1.relaciones,
    h2.anclas.trans h1.anclas, fun n => (h2.creador n).trans (h1.creador n),
    fun s => (h2.retirado s).trans (h1.retirado s), n2 ++ n1, ?_, ?_, ?_⟩
  · rw [e2, e1, List.append_assoc]
  · intro h hh
    rcases List.mem_append.mp hh with hh | hh
    · have ⟨x1, x2, x3, x4⟩ := p2 h hh
      exact ⟨List.mem_append_right _ x1, x2, x3, by rw [← h1.creador]; exact x4⟩
    · have ⟨x1, x2, x3, x4⟩ := p1 h hh
      exact ⟨List.mem_append_left _ x1, x2, x3, x4⟩
  · intro x hx hau hex hno
    rcases List.mem_append.mp hx with hx | hx
    · obtain ⟨h, hh, e⟩ := q1 x hx hau hex hno
      exact ⟨h, List.mem_append_right _ hh, e⟩
    · obtain ⟨h, hh, e⟩ := q2 x hx (by rw [h1.creador]; exact hau)
        ((existe_de h1.nodos h1.relaciones x).mpr hex)
        (fun r => hno ((h1.retirado _).mp r))
      exact ⟨h, List.mem_append_left _ hh, e⟩

/-- Un `actuar`, o no hace nada, o agrega una propuesta. -/
theorem actuar_solo_propuso (g : Grafo) (regla : Ident) (s : Sujeto) (t : String) :
    SoloPropuso g (g.actuar regla s t) regla t [s] := by
  rcases actuar_casos g regla s t with ⟨e, hno⟩ | ⟨au, hc, hex, hno, hp⟩
  · rw [e]
    refine ⟨rfl, rfl, rfl, fun _ => rfl, fun _ => Iff.rfl, [], rfl,
      (fun _ h => absurd h List.not_mem_nil), ?_⟩
    intro x hx ⟨au, hau⟩ hex hr
    simp at hx; subst hx
    exact absurd ⟨au, hau, hex, hr⟩ hno
  · rw [hp]
    refine ⟨by simp [Grafo.aplicar], by simp [Grafo.aplicar],
      by simp [Grafo.anclas, Grafo.aplicar, Hecho.ancla?],
      fun n => by simp [Grafo.creador, Grafo.aplicar], ?_,
      [⟨s, au, .propuesto, g.reloj, .texto t⟩], by simp [Grafo.aplicar], ?_, ?_⟩
    · intro x
      simp only [Grafo.retirado, Grafo.aplicar, List.cons_append, List.nil_append,
        List.mem_cons]
      constructor
      · intro ⟨f, hf, r1, r2, r3⟩
        rcases hf with rfl | hf
        · cases r3
        · exact ⟨f, hf, r1, r2, r3⟩
      · intro ⟨f, hf, r1, r2, r3⟩
        exact ⟨f, Or.inr hf, r1, r2, r3⟩
    · intro h hh
      simp at hh; subst hh
      exact ⟨List.mem_cons_self, rfl, rfl, hc⟩
    · intro x hx _ _ _
      simp at hx; subst hx
      exact ⟨_, List.mem_cons_self, rfl⟩

/-- Actuar sobre una lista de sujetos solo propone, sobre todos aquellos en que la regla
    podía. -/
theorem actuarSobre_solo_propuso (g : Grafo) (regla : Ident) (t : String) (ss : List Sujeto) :
    SoloPropuso g (g.actuarSobre regla t ss) regla t ss := by
  induction ss generalizing g with
  | nil => exact SoloPropuso.nada g regla t
  | cons s ss ih =>
    have := (actuar_solo_propuso g regla s t).trans (ih (g.actuar regla s t))
    simpa [Grafo.actuarSobre] using this

/-! ## El módulo -/

/-- Una implementación del módulo Acción sobre un estado `S`. Una sola operación: ejecutar
    una regla ahora. Quien llama nombra la regla y nada más: ni sobre qué actúa ni qué dice. -/
structure ModuloAccion (S : Type) where
  ejecutar : S → (regla : Ident) → S × Reporte

namespace ModuloAccion

variable {S Q : Type}

/-- El contrato, respecto de un módulo Grafo, de un módulo Consulta (que evalúa la condición)
    y de un lenguaje de reglas. -/
structure Cumple (m : ModuloAccion S) (G : ModuloGrafo S) (C : ModuloConsulta S Q Sujeto)
    (R : LenguajeReglas Q) : Prop where
  /-- Un nodo que no lleva una regla no hace nada. -/
  sin_regla : ∀ s regla, R.consulta.guardada (G.ver s) regla = none →
    G.ver (m.ejecutar s regla).1 = G.ver s
  /-- Ejecutar una regla es, en el modelo, actuar con el texto que la regla dice sobre una
      lista de sujetos. Esos sujetos los halla la condición: ninguno viene de otra parte. Y en
      un estado listo son todos los que la condición halla. -/
  con_regla : ∀ s regla q, R.consulta.guardada (G.ver s) regla = some q →
    ∃ ss, G.ver (m.ejecutar s regla).1 = (G.ver s).actuarSobre regla (R.dice q) ss ∧
      (∀ x ∈ ss, x ∈ (R.consulta.modelo q (G.ver s)).hallado) ∧
      (C.listo s → ∀ x ∈ (R.consulta.modelo q (G.ver s)).hallado, x ∈ ss)
  /-- Ejecutar termina de una de las tres maneras, y un "no se hizo" trae su aviso. -/
  reporta_bien : ∀ s regla, (m.ejecutar s regla).2.Bien
  /-- Si no reporta "se hizo", lo que se ve del grafo es igual. -/
  callado_no_cambia : ∀ s regla, (m.ejecutar s regla).2.resultado ≠ .seHizo →
    G.ver (m.ejecutar s regla).1 = G.ver s
  /-- En un estado listo, el reporte es el del modelo. -/
  listo_reporta : ∀ s regla, C.listo s → (m.ejecutar s regla).2 = R.reporta (G.ver s) regla

/-! ## Lo que sale de las leyes -/

/-- Ejecutar una regla no toca nodos, relaciones ni anclas, y no quita ningún hecho. -/
theorem ejecutar_conserva (m : ModuloAccion S) (G : ModuloGrafo S)
    (C : ModuloConsulta S Q Sujeto) (R : LenguajeReglas Q) (h : m.Cumple G C R) (s : S)
    (regla : Ident) :
    (G.ver (m.ejecutar s regla).1).nodos = (G.ver s).nodos ∧
    (G.ver (m.ejecutar s regla).1).relaciones = (G.ver s).relaciones ∧
    (G.ver (m.ejecutar s regla).1).anclas = (G.ver s).anclas ∧
    ∀ f ∈ (G.ver s).hechos, f ∈ (G.ver (m.ejecutar s regla).1).hechos := by
  cases hq : R.consulta.guardada (G.ver s) regla with
  | none => rw [h.sin_regla s regla hq]; exact ⟨rfl, rfl, rfl, fun _ hf => hf⟩
  | some q =>
    obtain ⟨ss, e, _, _⟩ := h.con_regla s regla q hq
    have sp := actuarSobre_solo_propuso (G.ver s) regla (R.dice q) ss
    obtain ⟨nuevos, en, _, _⟩ := sp.hechos
    rw [e]
    exact ⟨sp.nodos, sp.relaciones, sp.anclas, fun f hf => by rw [en]; simp [hf]⟩

/-- "Una acción del sistema es un hecho como cualquier otro: tiene autor, que es quien declaró
    la regla que la disparó" (principio 4). Todo hecho que aparece al ejecutar una regla es
    una propuesta, firmada por quien creó la regla, con el texto que la regla lleva, y sobre
    algo que su condición halla.

    DECISIÓN PENDIENTE (número 5 de `docs/spec/lean/README.md`): que una regla solo proponga.
    Con esto, sin una persona o un agente que acepte, el sistema no corrige nada declarado, y
    `docs/spec/principios/criterios.md` rechaza "un sistema que solo avisa y nunca puede
    corregir". Es de JP. -/
theorem lo_nuevo_es_propuesta (m : ModuloAccion S) (G : ModuloGrafo S)
    (C : ModuloConsulta S Q Sujeto) (R : LenguajeReglas Q) (h : m.Cumple G C R) (s : S)
    (regla : Ident) :
    ∃ nuevos, (G.ver (m.ejecutar s regla).1).hechos = nuevos ++ (G.ver s).hechos ∧
      ∀ f ∈ nuevos, f.como = .propuesto ∧ (G.ver s).creador regla = some f.autor ∧
        ∃ q, R.consulta.guardada (G.ver s) regla = some q ∧ f.dice = .texto (R.dice q) ∧
          f.sujeto ∈ (R.consulta.modelo q (G.ver s)).hallado := by
  cases hq : R.consulta.guardada (G.ver s) regla with
  | none => rw [h.sin_regla s regla hq]; exact ⟨[], rfl, fun _ hf => by cases hf⟩
  | some q =>
    obtain ⟨ss, e, hsub, _⟩ := h.con_regla s regla q hq
    obtain ⟨nuevos, en, hp, _⟩ := (actuarSobre_solo_propuso (G.ver s) regla (R.dice q) ss).hechos
    rw [e]
    refine ⟨nuevos, en, fun f hf => ?_⟩
    have ⟨x1, x2, x3, x4⟩ := hp f hf
    exact ⟨x2, x4, q, rfl, x3, hsub _ x1⟩

/-- Una regla retirada no hace nada: el estado se ve igual. -/
theorem retirada_no_ejecuta (m : ModuloAccion S) (G : ModuloGrafo S)
    (C : ModuloConsulta S Q Sujeto) (R : LenguajeReglas Q) (h : m.Cumple G C R) (s : S)
    (regla : Ident) (hr : (G.ver s).retirado (.nodo regla)) :
    G.ver (m.ejecutar s regla).1 = G.ver s :=
  h.sin_regla s regla (by simp [Lenguaje.guardada, hr])

/-- Si la condición no halla nada, la regla no hace nada. -/
theorem sin_hallazgos_no_actua (m : ModuloAccion S) (G : ModuloGrafo S)
    (C : ModuloConsulta S Q Sujeto) (R : LenguajeReglas Q) (h : m.Cumple G C R) (s : S)
    (regla : Ident) (q : Q) (hq : R.consulta.guardada (G.ver s) regla = some q)
    (hv : (R.consulta.modelo q (G.ver s)).hallado = []) :
    G.ver (m.ejecutar s regla).1 = G.ver s := by
  obtain ⟨ss, e, hsub, _⟩ := h.con_regla s regla q hq
  have : ss = [] := by
    cases ss with
    | nil => rfl
    | cons x xs => have := hsub x List.mem_cons_self; rw [hv] at this; cases this
  rw [e, this]; rfl

/-- La regla sí actúa. En un estado listo, sobre cada cosa que su condición halla y que
    existe, queda una propuesta nueva, si la regla tiene quien la creó. -/
theorem listo_actua (m : ModuloAccion S) (G : ModuloGrafo S) (C : ModuloConsulta S Q Sujeto)
    (R : LenguajeReglas Q) (h : m.Cumple G C R) (s : S) (hl : C.listo s) (regla : Ident)
    (q : Q) (hq : R.consulta.guardada (G.ver s) regla = some q) (x : Sujeto)
    (hx : x ∈ (R.consulta.modelo q (G.ver s)).hallado) (au : Autor)
    (hau : (G.ver s).creador regla = some au) (hex : (G.ver s).existe x) :
    ∃ nuevos, (G.ver (m.ejecutar s regla).1).hechos = nuevos ++ (G.ver s).hechos ∧
      ∃ f ∈ nuevos, f.sujeto = x ∧ f.como = .propuesto ∧ f.autor = au ∧
        f.dice = .texto (R.dice q) := by
  obtain ⟨ss, e, _, htodo⟩ := h.con_regla s regla q hq
  obtain ⟨nuevos, en, hp, hact⟩ :=
    (actuarSobre_solo_propuso (G.ver s) regla (R.dice q) ss).hechos
  have hno : ¬ (G.ver s).retirado (.nodo regla) := (R.consulta.guardada_de_texto _ _ _ hq).1
  obtain ⟨f, hf, ef⟩ := hact x (htodo hl x hx) ⟨au, hau⟩ hex hno
  have ⟨_, x2, x3, x4⟩ := hp f hf
  rw [e]
  refine ⟨nuevos, en, f, hf, ef, x2, ?_, x3⟩
  rw [hau] at x4; cases x4; rfl

/-- Si la condición de una regla no se pudo mirar, la regla no hace nada y lo dice: en un
    estado listo, ejecutar reporta "no se hizo" con su aviso, y lo que se ve del grafo es
    igual. -/
theorem sin_mirar_no_actua (m : ModuloAccion S) (G : ModuloGrafo S)
    (C : ModuloConsulta S Q Sujeto) (R : LenguajeReglas Q) (h : m.Cumple G C R)
    (hb : R.consulta.Bien) (s : S) (hl : C.listo s) (regla : Ident) (q : Q)
    (hq : R.consulta.guardada (G.ver s) regla = some q) (p : List String)
    (hn : (R.consulta.modelo q (G.ver s)).alcance = .nada p) :
    (m.ejecutar s regla).2.resultado = .noSeHizo ∧ (m.ejecutar s regla).2.avisos ≠ [] ∧
    G.ver (m.ejecutar s regla).1 = G.ver s := by
  have hv := (hb.honesta q).nada_es_nada (G.ver s) p hn
  have hr : (m.ejecutar s regla).2.resultado = .noSeHizo := by
    rw [h.listo_reporta s regla hl]
    simp [LenguajeReglas.reporta, hq, hv, hn, Reporte.noSeHizo]
  exact ⟨hr, (h.reporta_bien s regla).no_callado hr,
    h.callado_no_cambia s regla (by rw [hr]; intro x; cases x)⟩

/-- Preguntar no dispara nada: después de cualquier pregunta a Consulta o a Sostén no hay un
    solo hecho más. Una acción no corre porque alguien consultó
    (`docs/spec/abiertos/hooks.md`: "un hook no corre por una consulta"; principio 8). -/
theorem preguntar_no_dispara {α : Type} (G : ModuloGrafo S) (C : ModuloConsulta S Q α)
    (L : Lenguaje Q α) (So : ModuloSosten S) (hC : C.Cumple G L) (hS : So.Cumple G C) (s : S)
    (q : Q) (apoyo n : Ident) :
    (G.ver (C.preguntar s q).1).hechos = (G.ver s).hechos ∧
    (G.ver (C.evaluar s q).1).hechos = (G.ver s).hechos ∧
    (G.ver (So.estado s apoyo n).1).hechos = (G.ver s).hechos ∧
    (G.ver (So.dependientes s apoyo n).1).hechos = (G.ver s).hechos ∧
    (G.ver (So.dependeDe s apoyo n).1).hechos = (G.ver s).hechos := by
  rw [hC.preguntar_no_cambia, hC.evaluar_no_cambia, hS.estado_no_cambia,
    hS.dependientes_no_cambia, hS.dependeDe_no_cambia]
  exact ⟨rfl, rfl, rfl, rfl, rfl⟩

/-! ## Implementaciones tramposas que el contrato descarta -/

/-- La Acción que nunca hace nada. -/
def nuncaActua : ModuloAccion S := { ejecutar := fun s _ => (s, .noHaciaFalta) }

/-- No cumple en cuanto hay una regla con creador cuya condición halla algo que existe. -/
theorem nuncaActua_no_cumple (G : ModuloGrafo S) (C : ModuloConsulta S Q Sujeto)
    (R : LenguajeReglas Q) (hC : C.Cumple G R.consulta) (s : S) (regla : Ident) (q : Q)
    (hq : R.consulta.guardada (G.ver s) regla = some q) (x : Sujeto)
    (hx : x ∈ (R.consulta.modelo q (G.ver s)).hallado) (au : Autor)
    (hau : (G.ver s).creador regla = some au) (hex : (G.ver s).existe x) :
    ¬ (nuncaActua : ModuloAccion S).Cumple G C R := by
  intro h
  have hv := hC.preparar_no_cambia s
  obtain ⟨nuevos, en, f, hf, _⟩ := listo_actua _ G C R h (C.preparar s) (hC.preparar_listo s)
    regla q (by rw [hv]; exact hq) x (by rw [hv]; exact hx) au (by rw [hv]; exact hau)
    (by rw [hv]; exact hex)
  have : nuevos = [] := List.append_left_eq_self.mp en.symm
  rw [this] at hf; cases hf

/-- La Acción que deja un hecho que no sale de la regla. Si al ejecutar aparece un solo hecho
    nuevo y ese hecho no es una propuesta (declara), o no lo firma quien creó la regla, o
    habla de algo que la condición no halló, o dice un texto que no es el de la regla, no
    cumple. -/
theorem hecho_ajeno_no_cumple (m : ModuloAccion S) (G : ModuloGrafo S)
    (C : ModuloConsulta S Q Sujeto) (R : LenguajeReglas Q) (s : S) (regla : Ident) (f : Hecho)
    (hf : (G.ver (m.ejecutar s regla).1).hechos = f :: (G.ver s).hechos)
    (hmal : f.como ≠ .propuesto ∨ (G.ver s).creador regla ≠ some f.autor ∨
      ∀ q, R.consulta.guardada (G.ver s) regla = some q →
        f.sujeto ∉ (R.consulta.modelo q (G.ver s)).hallado ∨ f.dice ≠ .texto (R.dice q)) :
    ¬ m.Cumple G C R := by
  intro h
  obtain ⟨nuevos, en, hp⟩ := lo_nuevo_es_propuesta m G C R h s regla
  have : nuevos = [f] := by
    rw [hf] at en
    exact (List.append_cancel_right (as := [f]) en).symm
  have ⟨x1, x2, q, hq, x3, x4⟩ := hp f (by rw [this]; exact List.mem_cons_self)
  rcases hmal with hm | hm | hm
  · exact hm x1
  · exact hm x2
  · rcases hm q hq with hm | hm
    · exact hm x4
    · exact hm x3

/-! ## El contrato se puede cumplir -/

/-- El modelo, visto como Acción de sí mismo. -/
def referencia (R : LenguajeReglas Q) : ModuloAccion GrafoBien :=
  { ejecutar := fun g regla =>
      (⟨R.ejecutar g.val regla, R.ejecutar_bien g.val g.property regla⟩, R.reporta g.val regla) }

/-- Cumple con cualquier módulo Consulta sobre el mismo estado. -/
theorem referencia_cumple (R : LenguajeReglas Q) (C : ModuloConsulta GrafoBien Q Sujeto) :
    (referencia R).Cumple ModuloGrafo.referencia C R :=
  { sin_regla := fun g regla hq => by
      show R.ejecutar g.val regla = g.val
      simp only [LenguajeReglas.ejecutar]
      rw [show R.consulta.guardada g.val regla = none from hq]
    con_regla := fun g regla q hq => by
      refine ⟨(R.consulta.modelo q g.val).hallado, ?_, fun _ hx => hx, fun _ _ hx => hx⟩
      show R.ejecutar g.val regla = _
      simp only [LenguajeReglas.ejecutar]
      rw [show R.consulta.guardada g.val regla = some q from hq]
      rfl
    reporta_bien := fun g regla => R.reporta_bien g.val regla
    callado_no_cambia := fun g regla hr => R.callado_no_cambia g.val regla hr
    listo_reporta := fun _ _ _ => rfl }

end ModuloAccion

/-! ## Un ejemplo con Sostén

  No es el lenguaje de reglas de sldb. Es una sola regla posible, para mostrar que el contrato
  se cumple con un caso concreto y por qué Acción depende de Sostén: la condición pregunta por
  un estado.
-/
namespace Ejemplo

/-- Leer un número escrito con cifras. Hace lo que `String.toNat?`, escrito de modo que Lean
    lo pueda calcular dentro de una demostración. -/
def leerNumero (t : String) : Option Nat :=
  t.toList.foldl (fun acc c => acc.bind fun n =>
    if c.isDigit then some (n * 10 + (c.toNat - 48)) else none)
    (if t.isEmpty then none else some 0)

/-- La regla "proponer que se revise todo nodo que quedó suelto". Guardada como texto es el
    número del nodo que hace de tipo de relación "se apoya en". -/
def revisarSueltos : LenguajeReglas Ident :=
  { consulta :=
      { pide := fun apoyo g s => ∃ n ∈ g.nodos, s = .nodo n ∧ g.EnEstado apoyo n .suelto
        modelo := fun apoyo g =>
          { hallado := (g.nodos.filter (fun n => g.estado apoyo n = .suelto)).map Sujeto.nodo
            alcance := .todo }
        leer := leerNumero }
    dice := fun _ => "revisar: quedó sin apoyo" }

theorem revisarSueltos_bien : revisarSueltos.consulta.Bien := by
  refine ⟨fun apoyo => Consulta.Honesta.de ?_ ?_ ?_⟩
  · intro g x hx
    simp only [revisarSueltos, List.mem_map, List.mem_filter, decide_eq_true_eq] at hx
    obtain ⟨n, ⟨hn, he⟩, rfl⟩ := hx
    exact ⟨n, hn, rfl, by rw [← he]; exact estado_correcto g apoyo n⟩
  · intro g _ x ⟨n, hn, e, he⟩
    simp only [revisarSueltos, List.mem_map, List.mem_filter, decide_eq_true_eq]
    exact ⟨n, ⟨hn, (estado_es_el_calculado g apoyo n _ he).symm⟩, e.symm⟩
  · intro g p hp
    simp [revisarSueltos] at hp

/-- El grafo `soloLaFuncion` (`Modulos/Sosten.lean`) con un nodo más, el 3, que es la regla:
    Ana lo creó y declaró sobre él el texto "0". -/
def conRegla : Grafo :=
  { nodos := [3, 2, 1, 0], relaciones := [⟨4, 0, 1, 2⟩],
    hechos := [⟨.nodo 3, .persona "ana", .declarado, 2, .texto "0"⟩,
               ⟨.nodo 3, .persona "ana", .declarado, 1, .existe⟩, retirada 2],
    siguiente := 5, reloj := 5 }

theorem conRegla_bien : conRegla.Bien := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;>
    simp [conRegla, retirada, Grafo.existe] <;> omega

/-- Al ejecutar la regla queda una propuesta sobre el párrafo, firmada por Ana. Nadie le dijo
    a la regla sobre qué actuar ni qué decir: salió del grafo. -/
theorem la_regla_propone :
    (⟨.nodo 1, .persona "ana", .propuesto, 5, .texto "revisar: quedó sin apoyo"⟩ : Hecho) ∈
      (revisarSueltos.ejecutar conRegla 3).hechos := by
  decide

/-- Sobre ese grafo, la Acción que nunca hace nada no cumple el contrato. -/
theorem nuncaActua_falla :
    ¬ (ModuloAccion.nuncaActua : ModuloAccion GrafoBien).Cumple ModuloGrafo.referencia
      (ModuloConsulta.referencia revisarSueltos.consulta) revisarSueltos :=
  ModuloAccion.nuncaActua_no_cumple _ _ _
    (ModuloConsulta.referencia_cumple _ revisarSueltos_bien) ⟨conRegla, conRegla_bien⟩ 3 0
    (by decide)
    (.nodo 1) (by decide) (.persona "ana") (by decide) (by decide)

end Ejemplo

/-!
## Abierto

- **Corregir** (decisión 5). Una regla solo propone. Ver `lo_nuevo_es_propuesta`.
- **Qué regla produjo un hecho.** La propuesta la firma quien creó la regla, pero el hecho no
  dice cuál regla fue: `Hecho` no tiene dónde. Sin eso no se puede decir que una acción "se
  sostiene o cae como los demás" (principio 4) cuando su regla cae. Depende de la decisión 1
  (si el apoyo es del hecho).
- **Una regla en duda sigue actuando.** `docs/spec/estructuras.md`: una regla "se apoya en
  algo y puede quedar en duda". Aquí solo una regla retirada deja de actuar: la duda no es
  falsedad, y sldb no decide si algo es cierto. DECISIÓN PENDIENTE.
- **Qué dispara una acción.** `docs/spec/abiertos/hooks.md` (sin aprobar) nombra cuatro
  disparadores. Aquí solo existe "ejecutar ahora".
- **La regla está fuera de la red.** Lo que hace la regla (qué comprueba, qué propone) lo pone
  un lenguaje de Lean, no nodos. Lo mismo pasa con `Calculo` y con la comprobación de `pedir`.
  Hace falta un lenguaje de reglas interpretable dentro del grafo. Es la pieza más grande que
  falta, y depende de aprobar `docs/spec/abiertos/hooks.md`.
- **Antes y después; rechazar una escritura.** Rechazar ya es `Grafo.pedir`
  (`Nivel2_Edicion.lean`); falta unirlo con una regla guardada (decisión 22).
- **Las compuertas**: el alcance (qué puede tocar una regla) y la autoridad (que la regla no
  pueda más que quien la creó).
- **Lo ejecutable.** Una regla aquí solo consulta y propone. Correr algo por Puertos y anclar
  el resultado no está.
- **Si la condición miró solo una parte.** Aquí la regla actúa sobre lo que halló. No está
  dicho si debería esperar a mirar todo.
- **Repetir.** Ejecutar dos veces la misma regla deja dos propuestas iguales salvo por la
  fecha. No está dicho si debe notarlo.
-/

end SldbSpec
