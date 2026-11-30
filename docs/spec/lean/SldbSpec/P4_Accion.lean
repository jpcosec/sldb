/-
  Principio 4: el sistema actúa, también sobre sí mismo.

  "Una regla, un modelo o una acción son nodos como los demás. Y una acción del sistema es un
  hecho como cualquier otro: tiene autor, que es quien declaró la regla que la disparó."
  (`docs/spec/principios/fundamentos.md`, principio 4)

  Qué es un hook está propuesto en `docs/spec/abiertos/hooks.md` y no está aprobado: un nodo
  con disparador, condición (una consulta) y efecto. Los cuatro efectos son calcular, observar
  y anclar, proponer y rechazar. Aquí se traduce solo lo que el principio 4 ya fija.
-/
import SldbSpec.P6_Autoria

namespace SldbSpec

/-- Quién declaró un nodo: el autor del primer hecho declarado sobre él. Una regla es un nodo
    y se declara como cualquier otro. -/
def Grafo.declaroA (g : Grafo) (n : Ident) : Option Autor :=
  (g.hechos.reverse.find? (fun h => h.sujeto == .nodo n && h.como == .declarado)).map (·.autor)

/-- Lo que una acción del sistema puede dejar dicho. No incluye declarar: el sistema no
    declara por nadie. -/
inductive Efecto where
  | calcular
  | observar
  | proponer
  deriving DecidableEq, Repr

def Efecto.como : Efecto → Como
  | .calcular => .calculado
  | .observar => .observado
  | .proponer => .propuesto

/-- Una regla actúa: deja un hecho sobre `s`, firmado por quien declaró la regla. Si nadie
    declaró la regla, no actúa. -/
def Grafo.actuar (g : Grafo) (regla : Ident) (ef : Efecto) (s : Sujeto) (d : Dicho) (t : Nat) :
    Grafo :=
  match g.declaroA regla with
  | none => g
  | some au => g.decir { sujeto := s, autor := au, como := ef.como, cuando := t, dice := d }

/-- Toda acción tiene autor: el que declaró la regla. Una regla sin autor no actúa. -/
theorem actuar_tiene_autor (g : Grafo) (regla : Ident) (ef : Efecto) (s : Sujeto) (d : Dicho)
    (t : Nat) :
    (g.actuar regla ef s d t = g ∧ g.declaroA regla = none) ∨
    (∃ au h, g.declaroA regla = some au ∧ (g.actuar regla ef s d t).hechos = h :: g.hechos ∧
      h.autor = au ∧ h.como = ef.como) := by
  cases hd : g.declaroA regla with
  | none => left; simp [Grafo.actuar, hd]
  | some au =>
    right
    refine ⟨au, { sujeto := s, autor := au, como := ef.como, cuando := t, dice := d },
      rfl, ?_, rfl, rfl⟩
    simp [Grafo.actuar, hd, Grafo.decir]

/-- Una acción nunca deja un hecho declarado. Proponer es lo más que hace: declarar le toca a
    una persona o a un agente (`P6_Autoria.lean`). -/
theorem actuar_no_declara (g : Grafo) (regla : Ident) (ef : Efecto) (s : Sujeto) (d : Dicho)
    (t : Nat) (h : Hecho) (hh : h ∈ (g.actuar regla ef s d t).hechos) (hc : h.como = .declarado) :
    h ∈ g.hechos := by
  cases hd : g.declaroA regla with
  | none => simpa [Grafo.actuar, hd] using hh
  | some au =>
    simp [Grafo.actuar, hd, Grafo.decir] at hh
    rcases hh with rfl | hh
    · cases ef <;> simp [Efecto.como] at hc
    · exact hh

/-!
Rechazar, el cuarto efecto de un hook, es que un cambio pedido no entre. No deja un hecho:
está en `Nivel2_Edicion.lean`, `pedir_rechazado_no_cambia`.
-/

/-!
## Abierto

- El autor de una acción es quien declaró la regla (principio 4). Pero el principio 6 dice
  que el autor puede ser "una persona, un agente o un cálculo". Si una regla declarada por
  una persona calcula algo, ¿ese hecho calculado lo firma la persona o un cálculo? Aquí lo
  firma quien declaró la regla, como dice el principio 4, y por eso `P6_Autoria.lean` no
  exige que todo lo calculado lo firme un cálculo.
- Disparador, condición, y las cuatro puertas de un hook (condición, autor, alcance, origen):
  `docs/spec/abiertos/hooks.md`, sin aprobar.
- Qué pasa con las acciones de una regla que después se retira.
-/

end SldbSpec
