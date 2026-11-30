/-
  Contrato del módulo Árboles.

  `docs/spec/mecanismos/modulos.md`: "Lee una fuente como árbol de partes y la vuelve a
  escribir igual. Vale para todo tipo de fuente. Un árbol es grafo: nodos unidos por
  relaciones de estructura (qué contiene a qué, en qué orden)". Entrega: el árbol, la dirección
  de cada parte y la escritura de vuelta. No conoce modelos ni documentos.

  Qué se fijó con el coordinador (2026-11-30):

  - El árbol leído es un valor de afuera. Sus partes no tienen identidad del store: "un pedazo
    de archivo no tiene identidad para sldb" (`docs/spec/principios/README.md`, "Afuera, y los
    sensores"). Entra al grafo solo lo que se ancla.
  - Leer es total: "para entrar no se exige un tipo" (principio 5). Lo que no se puede partir
    queda como una sola parte con todo el texto. Lo que puede fallar es abrir la fuente, y eso
    es de Puertos.
  - La escritura de vuelta es exacta, byte a byte. Aquí una fuente es un `String`, que hace de
    los bytes del archivo.
  - La huella no se calcula aquí: es de Anclaje. Árboles entrega el contenido exacto de la
    parte. `modulos.md` todavía la pone en Árboles.

  Lo que pide a Puertos: nada en este archivo. Las operaciones reciben el texto ya leído. Quién
  abre la fuente es Puertos, y quien llama a Puertos es Anclaje o Proyección.

  Lo que usa de Grafo: nada, y por eso este archivo no lo importa. `modulos.md` dice que
  Árboles depende de Grafo. Eso espera la decisión de abajo.

  DECISIÓN PENDIENTE (JP): cómo queda adentro la estructura de un documento anclado entero.
  JP, 2026-11-27: ese documento "vive adentro, como nodos ingestados desde el documento", y se
  puede "proyectar por el AST estructural que tenía originalmente". Para eso qué contiene a qué
  y en qué orden tiene que estar adentro. Y a la vez "un anclaje crea solo un nodo". Hay dos
  salidas, las dos de JP, y aquí no se elige:
  (i) ingresar un documento entero es una secuencia de operaciones: un anclar por parte y
      después relacionar, con un tipo de estructura que el núcleo no nombra y con autor en
      quien ingresa. Falta decir dónde va el orden.
  (ii) la estructura va dentro del nodo ("otros nodos llevan solo información estructural",
      `docs/spec/estructuras.md`, "Nodo").
  Con cualquiera de las dos, lo que este contrato dice de `hijos` es lo que habría que guardar.
-/
namespace SldbSpec

/-- Tejer separadores y contenidos: `s0 ++ c1 ++ s1 ++ c2 ++ ... ++ sn`. Dice "en qué orden":
    el contenido de una parte es el de sus hijos, en su orden, con lo que haya entre ellos. -/
def tejer : List String → List String → String
  | s :: ss, c :: cs => s ++ c ++ tejer ss cs
  | s :: _, [] => s
  | [], _ => ""

/-- Una implementación del módulo Árboles. `A` es el árbol, `P` una parte dentro de un árbol y
    `D` una dirección: "cómo encontrar la parte ahora" (`docs/spec/estructuras.md`, "Ancla").

    Una parte (`P`) solo vale dentro del árbol del que salió. Lo que se guarda en un ancla es la
    dirección (`D`). -/
structure ModuloArboles (A P D : Type) where
  /-- Leer una fuente como árbol. Es total. -/
  leer : String → A
  /-- Escribir el árbol de vuelta. -/
  escribir : A → String
  /-- La parte que es la fuente entera. -/
  raiz : A → P
  /-- Qué contiene a qué, y en qué orden. -/
  hijos : A → P → List P
  /-- El contenido exacto de una parte, con lo que tenga adentro. -/
  contenido : A → P → String
  /-- Lo que hay en la fuente antes y después de la parte. -/
  contexto : A → P → String × String
  /-- La dirección de una parte. -/
  direccion : A → P → D
  /-- Las partes que una dirección nombra en este árbol. Ninguna: no está. Más de una: es
      ambigua, y no se elige (`docs/spec/principios/criterios.md`, principio 8: rechaza "elegir
      en silencio entre dos funciones que calzan con el nombre citado"). -/
  resolver : A → D → List P
  /-- Escribir un "dónde": la fuente y la dirección, como el texto que guarda un ancla. -/
  donde : String → D → String
  /-- Leer un "dónde": qué fuente y qué dirección dentro de ella. Quien emite las direcciones
      es quien las lee: por eso es de Árboles y no llega de afuera. -/
  lugar : String → Option (String × D)

namespace ModuloArboles

variable {A P D : Type}

/-- Ser parte de un árbol: la raíz, o un hijo de una parte. -/
inductive Parte (m : ModuloArboles A P D) (a : A) : P → Prop
  | raiz : Parte m a (m.raiz a)
  | hijo {p h : P} : Parte m a p → h ∈ m.hijos a p → Parte m a h

/-- `q` está dentro de `p`: es `p`, o cuelga de un hijo suyo. Es lo que Árboles contesta cuando
    se le pregunta si una parte contiene a otra. Anclar no deja esa relación en el grafo. -/
inductive Dentro (m : ModuloArboles A P D) (a : A) : P → P → Prop
  | misma (p : P) : Dentro m a p p
  | baja {p q h : P} : Dentro m a p q → h ∈ m.hijos a q → Dentro m a p h

/-- La escritura de vuelta con una sola parte cambiada: lo de antes, el contenido nuevo, lo de
    después. "Se cambia el nodo y se proyecta de nuevo a su archivo, sin tocar el resto"
    (`docs/spec/principios/README.md`, "Entrar y volver a salir"). -/
def reemplazar (m : ModuloArboles A P D) (a : A) (p : P) (c : String) : String :=
  (m.contexto a p).1 ++ c ++ (m.contexto a p).2

/-- El contrato. Todas las leyes hablan de árboles que salieron de leer una fuente. -/
structure Cumple (m : ModuloArboles A P D) : Prop where
  /-- "La vuelve a escribir igual." Descarta al que no lee, al que lee y pierde algo, y al que
      al escribir cambia espacios, comentarios u orden. -/
  ida_y_vuelta : ∀ f, m.escribir (m.leer f) = f
  /-- La raíz es la fuente entera. Descarta al que entrega partes con contenido inventado. -/
  raiz_entera : ∀ f, m.contenido (m.leer f) (m.raiz (m.leer f)) = f
  raiz_sin_contexto : ∀ f, m.contexto (m.leer f) (m.raiz (m.leer f)) = ("", "")
  /-- "Qué contiene a qué": el contenido de un hijo está dentro del de su padre, y su lugar en
      la fuente es ese. Descarta al que dice que una parte contiene a otra que está en otro
      lado, o que la ubica en otra copia del mismo texto. -/
  hijo_adentro : ∀ f p h, m.Parte (m.leer f) p → h ∈ m.hijos (m.leer f) p →
    ∃ pre post, m.contenido (m.leer f) p = pre ++ m.contenido (m.leer f) h ++ post ∧
      m.contexto (m.leer f) h =
        ((m.contexto (m.leer f) p).1 ++ pre, post ++ (m.contexto (m.leer f) p).2)
  /-- "En qué orden": el contenido de una parte es el de sus hijos tejido en su orden. Descarta
      al que entrega los hijos desordenados o repetidos. -/
  en_orden : ∀ f p, m.Parte (m.leer f) p →
    ∃ seps : List String, seps.length = (m.hijos (m.leer f) p).length + 1 ∧
      m.contenido (m.leer f) p =
        tejer seps ((m.hijos (m.leer f) p).map (m.contenido (m.leer f)))
  /-- "La dirección de cada parte": la dirección que el árbol da nombra esa parte y ninguna
      otra. Descarta al que da la misma dirección a todas, y al que da direcciones que después
      no encuentra. -/
  direccion_resuelve : ∀ f p, m.Parte (m.leer f) p →
    m.resolver (m.leer f) (m.direccion (m.leer f) p) = [p]
  /-- Resolver solo entrega partes del árbol. -/
  resolver_da_partes : ∀ f d p, p ∈ m.resolver (m.leer f) d → m.Parte (m.leer f) p
  /-- Un "dónde" escrito se lee de vuelta como la misma fuente y la misma dirección. Sin esto
      un Anclaje podía cumplir sin anclar nunca: bastaba no reconocer ninguna dirección. -/
  donde_ida_y_vuelta : ∀ f d, m.lugar (m.donde f d) = some (f, d)
  /-- Es un árbol: bajar de una parte a un hijo no puede volver a ella. Hay una medida que
      baja de padre a hijo. Descarta al que pone a la raíz como hija de sí misma. -/
  sin_ciclos : ∃ altura : A → P → Nat, ∀ f p h, m.Parte (m.leer f) p →
    h ∈ m.hijos (m.leer f) p → altura (m.leer f) h < altura (m.leer f) p

/-! ## Lo que sale de las leyes -/

/-- Toda parte está en su lugar: la fuente es lo de antes, la parte y lo de después. -/
theorem en_su_lugar (m : ModuloArboles A P D) (h : m.Cumple) (f : String) (p : P)
    (hp : m.Parte (m.leer f) p) :
    f = (m.contexto (m.leer f) p).1 ++ m.contenido (m.leer f) p ++
      (m.contexto (m.leer f) p).2 := by
  induction hp with
  | raiz => simp [h.raiz_sin_contexto, h.raiz_entera]
  | hijo hq hh ih =>
    obtain ⟨pre, post, hc, hx⟩ := h.hijo_adentro f _ _ hq hh
    rw [hx]
    simp only
    rw [hc] at ih
    simp only [String.append_assoc] at ih ⊢
    exact ih

/-- Toda dirección que Árboles entrega para una parte, escrita como "dónde" y vuelta a leer,
    resuelve a esa parte y a ninguna otra. Es lo que une las direcciones que Árboles emite con
    las que Anclaje sabe leer. -/
theorem donde_resuelve (m : ModuloArboles A P D) (h : m.Cumple) (fuente f : String) (p : P)
    (hp : m.Parte (m.leer f) p) :
    ∃ d, m.lugar (m.donde fuente (m.direccion (m.leer f) p)) = some (fuente, d) ∧
      m.resolver (m.leer f) d = [p] :=
  ⟨_, h.donde_ida_y_vuelta _ _, h.direccion_resuelve f p hp⟩

/-- El árbol cuya raíz es hija de sí misma no cumple. Es el caso del concilio: cumplía todas
    las leyes y un recorrido de los hijos no terminaba nunca. -/
theorem hijo_de_si_mismo_no_cumple (m : ModuloArboles A P D) (f : String) (p : P)
    (hp : m.Parte (m.leer f) p) (hh : p ∈ m.hijos (m.leer f) p) : ¬ m.Cumple := by
  intro h
  obtain ⟨altura, ha⟩ := h.sin_ciclos
  exact Nat.lt_irrefl _ (ha f p p hp hh)

/-- El que emite "dóndes" que después no sabe leer no cumple. -/
theorem donde_ilegible_no_cumple (m : ModuloArboles A P D) (f : String) (d : D)
    (hn : m.lugar (m.donde f d) = none) : ¬ m.Cumple := by
  intro h
  rw [h.donde_ida_y_vuelta] at hn
  cases hn

/-- Una dirección aguanta el paso de la fuente `t` a la fuente `t'`: si nombraba una parte,
    sigue nombrando una sola, con el mismo contenido. -/
def Aguanta (m : ModuloArboles A P D) (t t' : String) (d : D) : Prop :=
  ∀ p, m.resolver (m.leer t) d = [p] →
    ∃ p', m.resolver (m.leer t') d = [p'] ∧
      m.contenido (m.leer t') p' = m.contenido (m.leer t) p

/-- Direcciones estables: cambiar el contenido de una parte no mueve la dirección de otra
    parte que no la contiene ni está dentro de ella. Es una propiedad que cada lenguaje
    declara. El contrato de Árboles no la exige: con direcciones por posición, un cambio en
    una parte puede mover la dirección de otra. -/
def DireccionesEstables (m : ModuloArboles A P D) : Prop :=
  ∀ t p q c, m.Parte (m.leer t) p → m.Parte (m.leer t) q →
    ¬ m.Dentro (m.leer t) p q → ¬ m.Dentro (m.leer t) q p →
    m.Aguanta t (m.reemplazar (m.leer t) q c) (m.direccion (m.leer t) p)

/-- Escribir de vuelta una parte con el contenido que ya tenía da la misma fuente. -/
theorem reemplazar_lo_mismo (m : ModuloArboles A P D) (h : m.Cumple) (f : String) (p : P)
    (hp : m.Parte (m.leer f) p) :
    m.reemplazar (m.leer f) p (m.contenido (m.leer f) p) = f :=
  (en_su_lugar m h f p hp).symm

/-- Cambiar la raíz es cambiar la fuente entera. -/
theorem reemplazar_raiz (m : ModuloArboles A P D) (h : m.Cumple) (f c : String) :
    m.reemplazar (m.leer f) (m.raiz (m.leer f)) c = c := by
  simp [reemplazar, h.raiz_sin_contexto]

/-- Leer no confunde dos fuentes: el árbol guarda todo lo que la fuente decía. -/
theorem leer_distingue (m : ModuloArboles A P D) (h : m.Cumple) (f g : String)
    (e : m.leer f = m.leer g) : f = g := by
  rw [← h.ida_y_vuelta f, ← h.ida_y_vuelta g, e]

/-- Dos partes distintas de un árbol tienen direcciones distintas. -/
theorem direcciones_distintas (m : ModuloArboles A P D) (h : m.Cumple) (f : String) (p q : P)
    (hp : m.Parte (m.leer f) p) (hq : m.Parte (m.leer f) q)
    (e : m.direccion (m.leer f) p = m.direccion (m.leer f) q) : p = q := by
  have h1 := h.direccion_resuelve f p hp
  have h2 := h.direccion_resuelve f q hq
  rw [e, h2] at h1
  exact (List.cons.inj h1).1.symm

/-- Lo que está dentro de una parte es parte del árbol. -/
theorem dentro_es_parte (m : ModuloArboles A P D) (a : A) (p q : P) (hp : m.Parte a p)
    (hd : m.Dentro a p q) : m.Parte a q := by
  induction hd with
  | misma => exact hp
  | baja _ hh ih => exact Parte.hijo ih hh

/-- El contenido de lo que está dentro de una parte está dentro del contenido de esa parte.
    Es lo que permite anclar una parte y otra de adentro con un nodo cada una, sin que el
    contenido de una contradiga al de la otra. -/
theorem dentro_contenido (m : ModuloArboles A P D) (h : m.Cumple) (f : String) (p q : P)
    (hp : m.Parte (m.leer f) p) (hd : m.Dentro (m.leer f) p q) :
    ∃ pre post, m.contenido (m.leer f) p = pre ++ m.contenido (m.leer f) q ++ post := by
  induction hd with
  | misma => exact ⟨"", "", by simp⟩
  | baja hpq hh ih =>
    obtain ⟨pre, post, e⟩ := ih
    obtain ⟨pre', post', e', _⟩ :=
      h.hijo_adentro f _ _ (dentro_es_parte m _ _ _ hp hpq) hh
    exact ⟨pre ++ pre', post' ++ post, by rw [e, e']; simp only [String.append_assoc]⟩

/-! ## Implementaciones tramposas que el contrato descarta -/

/-- El que no lee: si lo que escribe no depende de la fuente, no cumple. -/
theorem no_leer_no_cumple (m : ModuloArboles A P D)
    (hc : ∀ f g, m.escribir (m.leer f) = m.escribir (m.leer g)) : ¬ m.Cumple := by
  intro h
  have e := hc "a" "b"
  rw [h.ida_y_vuelta, h.ida_y_vuelta] at e
  exact absurd e (by decide)

/-- El que da la misma dirección a dos partes distintas no cumple. -/
theorem misma_direccion_no_cumple (m : ModuloArboles A P D) (f : String) (p q : P)
    (hp : m.Parte (m.leer f) p) (hq : m.Parte (m.leer f) q) (hd : p ≠ q)
    (e : m.direccion (m.leer f) p = m.direccion (m.leer f) q) : ¬ m.Cumple :=
  fun h => hd (direcciones_distintas m h f p q hp hq e)

/-! ## El contrato se puede cumplir -/

/-- El caso más simple: texto sin forma. Una sola parte, la fuente entera. "Un documento sin
    modelo propio no queda fuera. Está en la clase más general, la de ser un árbol de partes"
    (`docs/spec/principios/README.md`, "Familias"). -/
def unaParte : ModuloArboles String Unit Unit :=
  { leer := id
    escribir := id
    raiz := fun _ => ()
    hijos := fun _ _ => []
    contenido := fun f _ => f
    contexto := fun _ _ => ("", "")
    direccion := fun _ _ => ()
    resolver := fun _ _ => [()]
    donde := fun f _ => f
    lugar := fun s => some (s, ()) }

theorem unaParte_cumple : unaParte.Cumple :=
  { ida_y_vuelta := fun _ => rfl
    raiz_entera := fun _ => rfl
    raiz_sin_contexto := fun _ => rfl
    hijo_adentro := fun _ _ _ _ hh => by simp [unaParte] at hh
    en_orden := fun f _ _ => ⟨[f], rfl, rfl⟩
    direccion_resuelve := fun _ _ _ => rfl
    resolver_da_partes := fun _ _ _ _ => Parte.raiz
    donde_ida_y_vuelta := fun _ _ => rfl
    sin_ciclos := ⟨fun _ _ => 0, fun _ _ _ _ hh => by simp [unaParte] at hh⟩ }

/-! ### Un caso con partes: la primera línea y el resto

Muestra que el contrato se cumple también cuando hay partes de verdad. No es un lenguaje útil:
es el árbol más chico que tiene raíz, dos hijos en orden y un separador entre ellos. -/

/-- Cortar en el primer salto de línea. -/
def cortar : List Char → Option (List Char × List Char)
  | [] => none
  | c :: cs =>
    if c = '\n' then some ([], cs)
    else match cortar cs with
      | some (a, b) => some (c :: a, b)
      | none => none

theorem cortar_une (l a b : List Char) (h : cortar l = some (a, b)) : l = a ++ '\n' :: b := by
  induction l generalizing a b with
  | nil => simp [cortar] at h
  | cons c cs ih =>
    simp only [cortar] at h
    split at h
    · rename_i hc
      cases h
      simp [hc]
    · split at h
      · rename_i a' b' hab
        cases h
        simp [ih a' b hab]
      · cases h

/-- Cortar una fuente en su primera línea y el resto. -/
def partir (f : String) : Option (String × String) :=
  match cortar f.toList with
  | some (a, b) => some (String.ofList a, String.ofList b)
  | none => none

theorem partir_une (f a b : String) (h : partir f = some (a, b)) : f = a ++ "\n" ++ b := by
  simp only [partir] at h
  split at h
  · rename_i a' b' hab
    cases h
    have e := cortar_une _ _ _ hab
    have : f = String.ofList (a' ++ '\n' :: b') := by rw [← e, String.ofList_toList]
    rw [this, String.ofList_append]
    have : ('\n' :: b') = ['\n'] ++ b' := rfl
    rw [this, String.ofList_append, String.append_assoc]
  · cases h

/-- Las tres partes posibles. -/
inductive Trozo where
  | todo
  | primera
  | resto
  deriving DecidableEq, Repr

/-- La letra con que se escribe cada trozo en un "dónde". -/
def Trozo.letra : Trozo → Char
  | .todo => 't'
  | .primera => 'p'
  | .resto => 'r'

def Trozo.deLetra (c : Char) : Option Trozo :=
  if c = 't' then some .todo else if c = 'p' then some .primera
  else if c = 'r' then some .resto else none

theorem Trozo.deLetra_letra (d : Trozo) : Trozo.deLetra d.letra = some d := by
  cases d <;> decide

/-- El árbol de primera línea y resto. El árbol es la fuente misma; las partes se calculan. -/
def primeraLinea : ModuloArboles String Trozo Trozo :=
  { leer := id
    escribir := id
    raiz := fun _ => .todo
    hijos := fun f p =>
      match p, partir f with
      | .todo, some _ => [.primera, .resto]
      | _, _ => []
    contenido := fun f p =>
      match p, partir f with
      | .primera, some (a, _) => a
      | .resto, some (_, b) => b
      | _, _ => f
    contexto := fun f p =>
      match p, partir f with
      | .primera, some (_, b) => ("", "\n" ++ b)
      | .resto, some (a, _) => (a ++ "\n", "")
      | _, _ => ("", "")
    direccion := fun _ p => p
    resolver := fun f d =>
      match d, partir f with
      | .todo, _ => [.todo]
      | d, some _ => [d]
      | _, none => []
    donde := fun f d => String.ofList (d.letra :: f.toList)
    lugar := fun s =>
      match s.toList with
      | c :: cs => (Trozo.deLetra c).map (fun d => (String.ofList cs, d))
      | [] => none }

/-- Una parte de este árbol es la raíz, o la fuente tiene dos líneas o más. -/
theorem primeraLinea_parte (f : String) (p : Trozo) (hp : primeraLinea.Parte f p) :
    p = .todo ∨ ∃ ab, partir f = some ab := by
  induction hp with
  | raiz => exact Or.inl rfl
  | hijo _ hh _ =>
    rename_i q h
    cases hq : partir f with
    | some ab => exact Or.inr ⟨ab, rfl⟩
    | none => cases q <;> simp [primeraLinea, hq] at hh

theorem primeraLinea_cumple : primeraLinea.Cumple :=
  { ida_y_vuelta := fun _ => rfl
    raiz_entera := fun f => by
      show (match Trozo.todo, partir f with
        | .primera, some (a, _) => a
        | .resto, some (_, b) => b
        | _, _ => f) = f
      split <;> first | rfl | contradiction
    raiz_sin_contexto := fun f => by
      show (match Trozo.todo, partir f with
        | .primera, some (_, b) => ("", "\n" ++ b)
        | .resto, some (a, _) => (a ++ "\n", "")
        | _, _ => ("", "")) = ("", "")
      split <;> first | rfl | contradiction
    hijo_adentro := fun f p h _ hh => by
      cases hq : partir f with
      | none => cases p <;> simp [primeraLinea, hq] at hh
      | some ab =>
        obtain ⟨a, b⟩ := ab
        have e := partir_une f a b hq
        cases p <;> simp [primeraLinea, hq] at hh
        rcases hh with rfl | rfl
        · exact ⟨"", "\n" ++ b, by simpa [primeraLinea, hq, String.append_assoc] using e,
            by simp [primeraLinea, hq]⟩
        · exact ⟨a ++ "\n", "", by simpa [primeraLinea, hq, String.append_assoc] using e,
            by simp [primeraLinea, hq]⟩
    en_orden := fun f p _ => by
      cases hq : partir f with
      | none => exact ⟨[primeraLinea.contenido f p], by cases p <;> simp [primeraLinea, hq],
          by cases p <;> simp [primeraLinea, hq, tejer]⟩
      | some ab =>
        obtain ⟨a, b⟩ := ab
        have e := partir_une f a b hq
        cases p
        · exact ⟨["", "\n", ""], by simp [primeraLinea, hq],
            by simpa [primeraLinea, hq, tejer, String.append_assoc] using e⟩
        · exact ⟨[a], by simp [primeraLinea], by simp [primeraLinea, hq, tejer]⟩
        · exact ⟨[b], by simp [primeraLinea], by simp [primeraLinea, hq, tejer]⟩
    direccion_resuelve := fun f p hp => by
      rcases primeraLinea_parte f p hp with rfl | ⟨ab, hq⟩
      · rfl
      · cases p <;> simp [primeraLinea, hq]
    resolver_da_partes := fun f d p hp => by
      cases hq : partir f with
      | none =>
        cases d <;> simp [primeraLinea, hq] at hp
        subst hp; exact Parte.raiz
      | some ab =>
        have hh : ∀ q, q ∈ [Trozo.primera, Trozo.resto] → primeraLinea.Parte f q := fun q hm =>
          Parte.hijo (p := .todo) Parte.raiz (by simpa [primeraLinea, hq] using hm)
        cases d <;> simp [primeraLinea, hq] at hp <;> subst hp
        · exact Parte.raiz
        · exact hh _ (by simp)
        · exact hh _ (by simp)
    donde_ida_y_vuelta := fun f d => by
      simp [primeraLinea, Trozo.deLetra_letra]
    sin_ciclos := ⟨fun _ p => match p with | .todo => 1 | _ => 0, fun f p h _ hh => by
      cases p <;> cases hq : partir f <;> simp [primeraLinea, hq] at hh ⊢
      rcases hh with rfl | rfl <;> simp⟩ }

/-- En este árbol las partes de verdad existen: una fuente de dos líneas tiene sus dos hijos. -/
theorem primeraLinea_tiene_partes :
    primeraLinea.hijos (primeraLinea.leer "a\nb") .todo = [.primera, .resto] ∧
    primeraLinea.contenido (primeraLinea.leer "a\nb") .primera = "a" ∧
    primeraLinea.contenido (primeraLinea.leer "a\nb") .resto = "b" := by
  decide

end ModuloArboles

end SldbSpec
