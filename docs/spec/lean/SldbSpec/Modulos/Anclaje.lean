/-
  Contrato del módulo Anclaje.

  `docs/spec/mecanismos/modulos.md`: "Ata un nodo a una parte de una fuente, recuerda qué vio
  y nota que cambió. Entrega: anclar, comprobar, anclar de nuevo. No decide qué significa el
  cambio ni a quién afecta."

  `docs/spec/estructuras.md`, "Ancla": dónde ("cómo encontrar la parte ahora"), qué se vio ("el
  contenido de la parte y su huella") y con qué regla se leyó ("qué cuenta como cambio y qué
  no. Dos lecturas distintas de la misma parte dan dos huellas").

  Anclaje no escribe en el grafo. Mira afuera y entrega la operación que Grafo aplica
  (`Grafo.paso`). Así "todo lo que le pasa al grafo es un paso" sigue valiendo.

  Qué se fijó con el coordinador (2026-11-30):

  - Una parte se reconoce por la dirección que guardó el ancla, y por nada más. La huella solo
    dice si cambió. "Se la nombra por dónde está, y si se mueve, ese lugar nombra lo que haya
    ahí ahora" (`docs/spec/principios/README.md`, "Afuera, y los sensores"). No se busca en
    otro lado: "la reconexión es consecuencia de un anclaje nuevo" (JP, 2026-11-27).
  - Anclar una parte que contiene otras da un nodo, y ninguna relación.
  - La huella es función del contenido y de la regla: el resumen de lo que la regla observa.
    Es la decisión pendiente 14 de `docs/spec/lean/README.md`; este contrato la fija así.
  - Comprobar es exacto respecto de la regla. La huella es un atajo en un solo sentido:
    huellas distintas, observado distinto. Nunca al revés ("no prueba que dos partes sean
    iguales", `docs/spec/estructuras.md`, "Huella").
  - Comprobar contesta una de cuatro cosas: igual, cambió, desapareció, no se pudo mirar. "No
    se pudo mirar" no deja ningún hecho (principio 8: "no hay" no es "no se miró").
  - Reformatear: lo decide la regla de lectura.

  Lo que pide a Puertos, y aquí llega como parámetro porque `Modulos/Puertos.lean` no existe
  todavía: abrir una fuente (`Afuera`), y la función de resumen (`Entorno.resumen`). También
  llegan como parámetro cómo se lee un "dónde" (`Entorno.lugar`) y qué reglas de lectura hay
  (`Entorno.reglas`): el spec no dice de qué módulo son.
-/
import SldbSpec.Modulos.Grafo
import SldbSpec.Modulos.Arboles

namespace SldbSpec

/-- Lo que contesta Puertos al abrir una fuente. "No está" y "no se pudo abrir" son respuestas
    distintas. -/
inductive Leido where
  | texto (t : String)
  | noEsta
  | fallo
  deriving DecidableEq, Repr

/-- El afuera en un momento: qué hay en cada fuente. Lo entrega Puertos. -/
abbrev Afuera := String → Leido

/-- Lo que Anclaje recibe y no es suyo. -/
structure Entorno (D : Type) where
  /-- Leer el "dónde" de un ancla: qué fuente y qué dirección dentro de ella. -/
  lugar : String → Option (String × D)
  /-- Las reglas de lectura, por nombre. Una regla dice qué se observa de un contenido: ahí
      se decide qué cuenta como cambio y qué no. -/
  reglas : String → Option (String → String)
  /-- El resumen con que se hace la huella. De Puertos. -/
  resumen : String → Nat

/-- Lo que hay hoy en un "dónde". -/
inductive Hallada where
  /-- La dirección nombra una parte, y este es su contenido exacto. -/
  | una (contenido : String)
  /-- La fuente no está, o la dirección no nombra nada. -/
  | ninguna
  /-- No se pudo abrir la fuente, no se entiende el "dónde", o la dirección nombra más de
      una parte. No se elige. -/
  | noSePudo
  deriving DecidableEq, Repr

/-- Buscar la parte: se abre la fuente, se lee como árbol y se resuelve la dirección. Es el
    único uso que Anclaje hace de Árboles, y la única forma de reconocer una parte.

    Consecuencia: si alguien inserta algo antes y la dirección es por posición, la dirección
    nombra otra cosa y el sensor dirá que cambió. Cuánto aguanta una dirección es de cada
    lenguaje, no del kernel. -/
def hallar {A P D : Type} (arb : ModuloArboles A P D) (e : Entorno D) (af : Afuera)
    (donde : String) : Hallada :=
  match e.lugar donde with
  | none => .noSePudo
  | some (f, d) =>
    match af f with
    | .fallo => .noSePudo
    | .noEsta => .ninguna
    | .texto t =>
      match arb.resolver (arb.leer t) d with
      | [] => .ninguna
      | [p] => .una (arb.contenido (arb.leer t) p)
      | _ => .noSePudo

/-- Lo que contesta comprobar. -/
inductive Comprobacion where
  | igual
  /-- Lo que la regla observa ya no es lo que el ancla vio. Trae la huella de lo de ahora. -/
  | cambio (huella : Nat)
  | desaparecio
  | noSePudo
  deriving DecidableEq, Repr

/-- La operación que deja dicho lo que se comprobó. "Igual" y "no se pudo mirar" no dejan
    nada: quien no pudo mirar no dice que algo cambió, ni que no cambió.

    Un cambio cuya huella nueva coincide con la del ancla no queda dicho: `notarCambio`
    decide por la huella (`misma_huella_no_es_cambio`). Comprobar sí lo ve. Para que quede
    hay que cambiar `notarCambio`, que es de Grafo. Va con la decisión pendiente 14.

    DECISIÓN PENDIENTE (15 de `docs/spec/lean/README.md`): si lo de afuera vuelve a lo que
    se vio, comprobar contesta "igual" y aquí no sale ninguna operación. El cambio que se
    había notado antes sigue dicho en el grafo. -/
def Comprobacion.op (au : Autor) (n : Ident) : Comprobacion → Option Op
  | .cambio h => some (.suma (.notarCambio au n (some h)))
  | .desaparecio => some (.suma (.notarCambio au n none))
  | .igual => none
  | .noSePudo => none

/-- Una implementación del módulo Anclaje. Cada operación mira el afuera y entrega, si
    corresponde, la operación que Grafo aplica. -/
structure ModuloAnclaje where
  /-- Anclar: autor, dónde y con qué regla. -/
  anclar : Afuera → Autor → String → String → Option Op
  /-- Comprobar un ancla contra lo que hay afuera ahora. -/
  comprobar : Afuera → Ancla → Comprobacion
  /-- Anclar de nuevo un nodo que ya existe: autor, nodo, dónde, regla y motivo.

      ABIERTO: kimun separa releer (una observación nueva de la misma unidad) de reapuntar
      (cambiar el dónde, que se declara). Aquí es una sola operación, como en el modelo. -/
  reanclar : Afuera → Autor → Ident → String → String → String → Option Op

namespace ModuloAnclaje

variable {A P D : Type}

/-- El contrato, sobre una implementación de Árboles y un entorno. -/
structure Cumple (m : ModuloAnclaje) (arb : ModuloArboles A P D) (e : Entorno D) : Prop where
  /-- Anclar guarda lo que hay: el contenido exacto de la parte y la huella de lo que la
      regla observa. Descarta al que ancla sin leer y al que inventa la huella. -/
  ancla_lo_visto : ∀ af au donde regla r c, e.reglas regla = some r →
    hallar arb e af donde = .una c →
    m.anclar af au donde regla = some (.suma (.anclar au donde c (e.resumen (r c)) regla))
  /-- Sin parte o sin regla no se ancla. Descarta al que crea un nodo atado a nada. -/
  no_ancla_a_ciegas : ∀ af au donde regla,
    (e.reglas regla = none ∨ ∀ c, hallar arb e af donde ≠ .una c) →
    m.anclar af au donde regla = none
  /-- "Igual" justo cuando la parte está y la regla observa lo mismo que en lo que el ancla
      guardó. Descarta al que nunca nota nada, y al que solo compara huellas. -/
  igual_exacto : ∀ af an, m.comprobar af an = .igual ↔
    ∃ r c, e.reglas an.regla = some r ∧ hallar arb e af an.donde = .una c ∧
      r c = r an.contenido
  /-- "Cambió" justo cuando la parte está y la regla observa otra cosa. La huella que trae
      es la de lo de ahora. Descarta al que avisa cambios que no hay. -/
  cambio_exacto : ∀ af an h, m.comprobar af an = .cambio h ↔
    ∃ r c, e.reglas an.regla = some r ∧ hallar arb e af an.donde = .una c ∧
      r c ≠ r an.contenido ∧ h = e.resumen (r c)
  /-- "Desapareció" justo cuando la fuente no está o la dirección no nombra nada. Descarta
      al que confunde "no está" con "no pude mirar". -/
  desaparecio_exacto : ∀ af an, m.comprobar af an = .desaparecio ↔
    hallar arb e af an.donde = .ninguna
  /-- Anclar de nuevo guarda lo que hay, igual que anclar, y lleva el motivo. -/
  reancla_lo_visto : ∀ af au n donde regla motivo r c, e.reglas regla = some r →
    hallar arb e af donde = .una c →
    m.reanclar af au n donde regla motivo =
      some (.suma (.reanclar au n donde c (e.resumen (r c)) regla motivo))
  no_reancla_a_ciegas : ∀ af au n donde regla motivo,
    (e.reglas regla = none ∨ ∀ c, hallar arb e af donde ≠ .una c) →
    m.reanclar af au n donde regla motivo = none

/-! ## Lo que sale de las leyes -/

/-- "No se pudo mirar" es todo lo demás: no se pudo buscar la parte, o está y no se conoce la
    regla con que se leyó. -/
theorem noSePudo_exacto (m : ModuloAnclaje) (arb : ModuloArboles A P D) (e : Entorno D)
    (h : m.Cumple arb e) (af : Afuera) (an : Ancla) :
    m.comprobar af an = .noSePudo ↔
      hallar arb e af an.donde = .noSePudo ∨
      (e.reglas an.regla = none ∧ ∃ c, hallar arb e af an.donde = .una c) := by
  have hi := h.igual_exacto af an
  have hc := fun x => h.cambio_exacto af an x
  have hd := h.desaparecio_exacto af an
  constructor
  · intro hn
    cases hh : hallar arb e af an.donde with
    | noSePudo => exact Or.inl rfl
    | ninguna => rw [hd.mpr hh] at hn; cases hn
    | una c =>
      right
      cases hr : e.reglas an.regla with
      | none => exact ⟨rfl, c, rfl⟩
      | some r =>
        by_cases heq : r c = r an.contenido
        · rw [hi.mpr ⟨r, c, hr, hh, heq⟩] at hn; cases hn
        · rw [(hc _).mpr ⟨r, c, hr, hh, heq, rfl⟩] at hn; cases hn
  · intro hx
    cases hm : m.comprobar af an with
    | noSePudo => rfl
    | igual =>
      obtain ⟨r, c, hr, hh, _⟩ := hi.mp hm
      rcases hx with hx | ⟨hx, _⟩
      · rw [hh] at hx; cases hx
      · rw [hr] at hx; cases hx
    | cambio x =>
      obtain ⟨r, c, hr, hh, _⟩ := (hc x).mp hm
      rcases hx with hx | ⟨hx, _⟩
      · rw [hh] at hx; cases hx
      · rw [hr] at hx; cases hx
    | desaparecio =>
      have hh := hd.mp hm
      rcases hx with hx | ⟨_, c, hx⟩
      · rw [hh] at hx; cases hx
      · rw [hh] at hx; cases hx

/-- Lo recién anclado no cambió: comprobar contra el mismo afuera contesta "igual". -/
theorem recien_anclado_igual (m : ModuloAnclaje) (arb : ModuloArboles A P D) (e : Entorno D)
    (h : m.Cumple arb e) (af : Afuera) (n : Ident) (donde regla c : String) (hu t : Nat)
    (r : String → String) (hr : e.reglas regla = some r)
    (hh : hallar arb e af donde = .una c) :
    m.comprobar af ⟨n, donde, c, hu, regla, t⟩ = .igual :=
  (h.igual_exacto af _).mpr ⟨r, c, hr, hh, rfl⟩

/-- Anclar, visto en el grafo: nace un nodo y ninguna relación, su ancla guarda lo que había
    afuera, y comprobarla en ese momento contesta "igual". Vale también si la parte contiene
    otras: un anclaje, un nodo (JP, 2026-11-27: "un anclaje crea solo un nodo"). -/
theorem anclar_en_el_grafo (m : ModuloAnclaje) (arb : ModuloArboles A P D) (e : Entorno D)
    (h : m.Cumple arb e) (af : Afuera) (au : Autor) (donde regla c : String)
    (r : String → String) (hau : au.esCalculo = false) (hr : e.reglas regla = some r)
    (hh : hallar arb e af donde = .una c) (g : Grafo) :
    ∃ op an, m.anclar af au donde regla = some op ∧
      (g.paso op).nodos = g.siguiente :: g.nodos ∧
      (g.paso op).relaciones = g.relaciones ∧
      (g.paso op).anclaVigente g.siguiente = some an ∧
      an.contenido = c ∧ an.huella = e.resumen (r c) ∧
      m.comprobar af an = .igual := by
  have ha := anclar_un_nodo g au donde c (e.resumen (r c)) regla hau
  exact ⟨_, _, h.ancla_lo_visto af au donde regla r c hr hh, ha.1, ha.2.1, ha.2.2, rfl, rfl,
    recien_anclado_igual m arb e h af _ donde regla c _ _ r hr hh⟩

/-- El atajo de la huella, en el sentido en que vale. Si el ancla guardó la huella de lo que
    vio y la huella de lo de ahora es otra, comprobar contesta "cambió". -/
theorem huella_distinta_es_cambio (m : ModuloAnclaje) (arb : ModuloArboles A P D)
    (e : Entorno D) (h : m.Cumple arb e) (af : Afuera) (an : Ancla) (r : String → String)
    (c : String) (hr : e.reglas an.regla = some r)
    (hh : hallar arb e af an.donde = .una c)
    (hon : an.huella = e.resumen (r an.contenido)) (hd : e.resumen (r c) ≠ an.huella) :
    m.comprobar af an = .cambio (e.resumen (r c)) := by
  refine (h.cambio_exacto af an _).mpr ⟨r, c, hr, hh, ?_, rfl⟩
  intro heq
  exact hd (by rw [hon, heq])

/-- Reformatear lo decide la regla de lectura. La misma parte, vista con dos reglas: la que
    no mira el formato contesta "igual"; la que lo mira contesta "cambió". Cierra el caso
    que `docs/spec/principios/criterios.md` dejó sin decidir ("la huella cambia y el sentido
    no"). -/
theorem reformatear_lo_decide_la_regla (m : ModuloAnclaje) (arb : ModuloArboles A P D)
    (e : Entorno D) (h : m.Cumple arb e) (af : Afuera) (n : Ident)
    (donde visto ahora regla1 regla2 : String) (hu1 hu2 t : Nat) (r1 r2 : String → String)
    (h1 : e.reglas regla1 = some r1) (h2 : e.reglas regla2 = some r2)
    (hh : hallar arb e af donde = .una ahora)
    (igual1 : r1 ahora = r1 visto) (distinto2 : r2 ahora ≠ r2 visto) :
    m.comprobar af ⟨n, donde, visto, hu1, regla1, t⟩ = .igual ∧
    m.comprobar af ⟨n, donde, visto, hu2, regla2, t⟩ = .cambio (e.resumen (r2 ahora)) :=
  ⟨(h.igual_exacto af _).mpr ⟨r1, ahora, h1, hh, igual1⟩,
   (h.cambio_exacto af _ _).mpr ⟨r2, ahora, h2, hh, distinto2, rfl⟩⟩

/-- Lo comprobado queda dicho en el grafo: un cambio (si la huella nueva no es la del ancla)
    o una desaparición dejan un hecho observado sobre ese nodo. Qué se sigue de eso no es de
    Anclaje. -/
theorem comprobado_queda_dicho (g : Grafo) (au : Autor) (n : Ident) (an : Ancla)
    (c : Comprobacion) (hv : g.anclaVigente n = some an) (hn : n ∈ g.nodos)
    (hc : c = .desaparecio ∨ ∃ h, c = .cambio h ∧ h ≠ an.huella) :
    ∃ op hu, c.op au n = some op ∧
      (⟨.nodo n, au, .observado, g.reloj, .cambio hu⟩ : Hecho) ∈ (g.paso op).hechos := by
  rcases hc with rfl | ⟨h, rfl, hne⟩
  · exact ⟨_, none, rfl, by simp [Grafo.paso, OpSuma.delta, hv, hn, Grafo.aplicar]⟩
  · exact ⟨_, some h, rfl, by simp [Grafo.paso, OpSuma.delta, hv, hn, hne, Grafo.aplicar]⟩

/-! ## Implementaciones tramposas que el contrato descarta -/

/-- El que ancla sin leer: si guarda un contenido que no es el de la parte, no cumple. -/
theorem anclar_sin_leer_no_cumple (m : ModuloAnclaje) (arb : ModuloArboles A P D)
    (e : Entorno D) (af : Afuera) (au : Autor) (donde regla c c' : String) (hu : Nat)
    (r : String → String) (hr : e.reglas regla = some r)
    (hh : hallar arb e af donde = .una c) (hd : c' ≠ c)
    (hm : m.anclar af au donde regla = some (.suma (.anclar au donde c' hu regla))) :
    ¬ m.Cumple arb e := by
  intro h
  rw [h.ancla_lo_visto af au donde regla r c hr hh] at hm
  injection hm with hm
  injection hm with hm
  injection hm with _ _ hc
  exact hd hc.symm

/-- El que nunca nota nada: si contesta siempre "igual", no cumple en cuanto una parte
    desaparece. -/
theorem nunca_nota_no_cumple (m : ModuloAnclaje) (arb : ModuloArboles A P D) (e : Entorno D)
    (hm : ∀ af an, m.comprobar af an = .igual) (af : Afuera) (an : Ancla)
    (hh : hallar arb e af an.donde = .ninguna) : ¬ m.Cumple arb e := by
  intro h
  have := (h.desaparecio_exacto af an).mpr hh
  rw [hm] at this
  cases this

/-! ## El contrato se puede cumplir -/

/-- La implementación de referencia: hace lo que el contrato dice, sobre cualquier Árboles. -/
def referencia (arb : ModuloArboles A P D) (e : Entorno D) : ModuloAnclaje :=
  { anclar := fun af au donde regla =>
      match e.reglas regla, hallar arb e af donde with
      | some r, .una c => some (.suma (.anclar au donde c (e.resumen (r c)) regla))
      | _, _ => none
    comprobar := fun af an =>
      match hallar arb e af an.donde, e.reglas an.regla with
      | .ninguna, _ => .desaparecio
      | .una c, some r =>
        if r c = r an.contenido then .igual else .cambio (e.resumen (r c))
      | _, _ => .noSePudo
    reanclar := fun af au n donde regla motivo =>
      match e.reglas regla, hallar arb e af donde with
      | some r, .una c =>
        some (.suma (.reanclar au n donde c (e.resumen (r c)) regla motivo))
      | _, _ => none }

theorem referencia_cumple (arb : ModuloArboles A P D) (e : Entorno D) :
    (referencia arb e).Cumple arb e :=
  { ancla_lo_visto := fun af au donde regla r c hr hh => by simp [referencia, hr, hh]
    no_ancla_a_ciegas := fun af au donde regla hx => by
      simp only [referencia]
      split
      · rename_i r c hr hh
        rcases hx with hx | hx
        · rw [hr] at hx; cases hx
        · exact absurd hh (hx c)
      · rfl
    igual_exacto := fun af an => by
      simp only [referencia]
      split
      · rename_i hh; simp [hh]
      · rename_i c r hh hr
        simp only [hh, hr]
        split <;> simp_all
      · rename_i h1 h2
        constructor
        · intro hx; cases hx
        · rintro ⟨r, c, hr, hh, _⟩
          exact absurd hr (by intro hr'; exact h2 c r hh hr')
    cambio_exacto := fun af an x => by
      simp only [referencia]
      split
      · rename_i hh; simp [hh]
      · rename_i c r hh hr
        simp only [hh, hr]
        split
        · simp_all
        · rename_i hne
          constructor
          · intro hx; cases hx; exact ⟨r, c, rfl, rfl, hne, rfl⟩
          · rintro ⟨r', c', hr', hc', _, hx⟩
            cases hr'; cases hc'; rw [hx]
      · rename_i h1 h2
        constructor
        · intro hx; cases hx
        · rintro ⟨r, c, hr, hh, _⟩
          exact absurd hr (by intro hr'; exact h2 c r hh hr')
    desaparecio_exacto := fun af an => by
      simp only [referencia]
      split
      · rename_i hh; simp [hh]
      · rename_i c r hh hr
        simp only [hh]
        split <;> simp
      · rename_i h1 h2
        constructor
        · intro hx; cases hx
        · intro hh; exact absurd hh h1
    reancla_lo_visto := fun af au n donde regla motivo r c hr hh => by
      simp [referencia, hr, hh]
    no_reancla_a_ciegas := fun af au n donde regla motivo hx => by
      simp only [referencia]
      split
      · rename_i r c hr hh
        rcases hx with hx | hx
        · rw [hr] at hx; cases hx
        · exact absurd hh (hx c)
      · rfl }

/-! ## El caso del concilio: huella constante y comparar solo huellas -/

/-- Una implementación que compara solo huellas. Es la de referencia, salvo `comprobar`. -/
def soloHuella (arb : ModuloArboles A P D) (e : Entorno D) : ModuloAnclaje :=
  { referencia arb e with
    comprobar := fun af an =>
      match hallar arb e af an.donde, e.reglas an.regla with
      | .ninguna, _ => .desaparecio
      | .una c, some r =>
        if e.resumen (r c) = an.huella then .igual else .cambio (e.resumen (r c))
      | _, _ => .noSePudo }

/-- Con un resumen que da siempre lo mismo, comparar solo huellas no cumple: basta una parte
    cuyo contenido observado cambió. La huella "cambia si el contenido cambia", y esta no. -/
theorem soloHuella_no_cumple (arb : ModuloArboles A P D) (e : Entorno D) (k : Nat)
    (hk : ∀ s, e.resumen s = k) (af : Afuera) (donde regla visto ahora : String)
    (r : String → String) (hr : e.reglas regla = some r)
    (hh : hallar arb e af donde = .una ahora) (hd : r ahora ≠ r visto) :
    ¬ (soloHuella arb e).Cumple arb e := by
  intro h
  have hi : (soloHuella arb e).comprobar af ⟨0, donde, visto, k, regla, 0⟩ = .igual := by
    simp [soloHuella, hh, hr, hk]
  obtain ⟨r', c', hr', hc', heq⟩ := (h.igual_exacto af _).mp hi
  simp only at hr' hc' heq
  rw [hr] at hr'; cases hr'
  rw [hh] at hc'; cases hc'
  exact hd heq

/-- Un entorno de ejemplo: el "dónde" es la fuente entera, hay una sola regla (mirar el texto
    tal cual) y el resumen es constante. -/
def entornoConstante : Entorno Unit :=
  { lugar := fun s => some (s, ()), reglas := fun _ => some id, resumen := fun _ => 0 }

/-- El caso existe: sobre el árbol de una sola parte, con ese entorno, comparar solo huellas
    no cumple. La fuente decía "a" y ahora dice "b". -/
theorem soloHuella_no_cumple_ejemplo :
    ¬ (soloHuella ModuloArboles.unaParte entornoConstante).Cumple ModuloArboles.unaParte
      entornoConstante :=
  soloHuella_no_cumple ModuloArboles.unaParte entornoConstante 0 (fun _ => rfl)
    (fun _ => .texto "b") "f" "literal" "a" "b" id rfl rfl (by decide)

/-!
## Abierto

- **Candidatos.** Si la dirección ya no nombra la parte, se podría ofrecer partes de otra
  dirección con la misma huella. Si se agrega, entran como hechos propuestos y nunca
  reconectan (JP: "la reconexión es consecuencia de un anclaje nuevo"). No está en el
  contrato.
- **Releer y reapuntar** como dos operaciones (kimun) o una (aquí).
- **Un cambio con la misma huella** no queda dicho en el grafo (ver `Comprobacion.op`).
- **Si lo de afuera vuelve a lo que se vio** (decisión pendiente 15).
- **Quién firma lo que nota un sensor** (decisión pendiente 4): aquí el autor llega de quien
  pide comprobar.
- **De quién son las reglas de lectura y la forma de escribir un "dónde".** Aquí llegan en
  `Entorno`.
- **Un ancla a algo que no es un archivo** (el resultado de ejecutar algo):
  `docs/spec/abiertos/hooks.md`.
- **Juntar** varios anclajes que dicen lo mismo no es de este módulo.
-/

end ModuloAnclaje

end SldbSpec
