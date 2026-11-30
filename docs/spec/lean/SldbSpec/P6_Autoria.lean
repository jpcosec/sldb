/-
  Principio 6: todo lo dicho es dicho por alguien.

  "Cada hecho tiene autor: una persona, un agente o un cálculo. Registrar algo no lo vuelve
  cierto." (`docs/spec/principios/fundamentos.md`, principio 6)

  Que todo hecho trae autor, forma de saberse y momento lo garantiza el tipo `Hecho`: no se
  puede construir uno sin esos tres campos. Aquí va lo que el tipo no garantiza.
-/
import SldbSpec.Operaciones

namespace SldbSpec

/-- Un autor que es un cálculo. -/
def Autor.esCalculo : Autor → Bool
  | .calculo _ => true
  | _ => false

/-- Un cálculo no declara ni observa: lo que firma un cálculo es calculado o propuesto.
    README, "Lo que resulta": decir que dos cosas son la misma "es una relación que alguien
    declara, una persona o un agente"; "un parecido que encuentra una máquina es una
    sugerencia hasta que alguien lo declara". -/
def Hecho.autoriaBien (h : Hecho) : Prop :=
  h.autor.esCalculo = true → (h.como = .calculado ∨ h.como = .propuesto)

def Grafo.autoriaBien (g : Grafo) : Prop :=
  ∀ h ∈ g.hechos, h.autoriaBien

/-- Decir un hecho con autoría correcta conserva la autoría del grafo. -/
theorem decir_autoria (g : Grafo) (h : Hecho) (hg : g.autoriaBien) (hh : h.autoriaBien) :
    (g.decir h).autoriaBien := by
  intro x hx
  simp [Grafo.decir] at hx
  rcases hx with rfl | hx
  · exact hh
  · exact hg x hx

/-- Retirar lo hace una persona o un agente, nunca un cálculo. -/
theorem retirar_autoria (g : Grafo) (s : Sujeto) (au : Autor) (t : Nat)
    (hg : g.autoriaBien) (hau : au.esCalculo = false) : (g.retirar s au t).autoriaBien := by
  apply decir_autoria g _ hg
  intro h
  simp [hau] at h

/-- Aceptar una propuesta la vuelve declarada con el autor que acepta, que no es un
    cálculo. La propuesta original sigue en el grafo. -/
theorem aceptar_autoria (g : Grafo) (h : Hecho) (au : Autor) (t : Nat)
    (hg : g.autoriaBien) (hau : au.esCalculo = false) : (g.aceptar h au t).autoriaBien := by
  apply decir_autoria g _ hg
  intro hc
  simp [hau] at hc

theorem aceptar_conserva_propuesta (g : Grafo) (h : Hecho) (au : Autor) (t : Nat)
    (hh : h ∈ g.hechos) : h ∈ (g.aceptar h au t).hechos := by
  simp [Grafo.aceptar, Grafo.decir, hh]

/-- Rehacer lo calculado solo agrega hechos calculados. -/
theorem recalcular_solo_calculados (g : Grafo) (c : Calculo) :
    ∀ h ∈ (g.recalcular c).hechos, h ∈ g.noCalculados ∨ h.como = .calculado := by
  intro h hh
  simp [Grafo.recalcular] at hh
  rcases hh with hh | hh
  · exact Or.inr (c.solo_calculados _ h hh)
  · exact Or.inl hh

end SldbSpec
