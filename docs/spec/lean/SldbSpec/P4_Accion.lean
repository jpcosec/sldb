/-
  Principio 4: el sistema actúa, también sobre sí mismo.

  "Una regla, un modelo o una acción son nodos como los demás. Y una acción del sistema es un
  hecho como cualquier otro: tiene autor, que es quien declaró la regla que la disparó."
  (`docs/spec/principios/fundamentos.md`, principio 4)

  Qué es un hook está propuesto en `docs/spec/abiertos/hooks.md` y no está aprobado. Aquí se
  traduce lo que el principio 4 ya fija: que la regla es un nodo, que la acción deja un hecho
  y de quién es. Lo demás está marcado.
-/
import SldbSpec.Pasos
import SldbSpec.P6_Autoria

namespace SldbSpec

/-- Una regla es un nodo: se crea como cualquier otro, y quien la creó queda dicho. -/
theorem regla_es_nodo (g : Grafo) (au : Autor) (hau : au.esCalculo = false) :
    let g' := g.paso (.suma (.crearNodo au))
    g.siguiente ∈ g'.nodos ∧
    (⟨.nodo g.siguiente, au, .declarado, g.reloj, .existe⟩ : Hecho) ∈ g'.hechos := by
  simp [Grafo.paso, Grafo.aplicar, OpSuma.delta, hau]

/-- Lo que deja una regla al actuar: nada, o una propuesta firmada por quien creó la regla. -/
theorem actuar_delta (g : Grafo) (regla : Ident) (s : Sujeto) (t : String) :
    ((OpSuma.actuar regla s t).delta g).hechos = [] ∨
    ∃ au, g.creador regla = some au ∧ g.existe s ∧ ¬ g.retirado (.nodo regla) ∧
      ((OpSuma.actuar regla s t).delta g).hechos = [⟨s, au, .propuesto, g.reloj, .texto t⟩] := by
  simp only [OpSuma.delta]
  split
  · exact Or.inl rfl
  · rename_i au hc
    split
    · rename_i hg
      exact Or.inr ⟨au, hc, hg.1, hg.2, rfl⟩
    · exact Or.inl rfl

/-- Toda acción tiene autor, y es quien creó la regla. Lo que deja es una propuesta. -/
theorem actuar_autor (g : Grafo) (regla : Ident) (s : Sujeto) (t : String) (h : Hecho)
    (hh : h ∈ (g.paso (.suma (.actuar regla s t))).hechos) (hn : h ∉ g.hechos) :
    g.creador regla = some h.autor ∧ h.como = .propuesto ∧ h.sujeto = s := by
  rcases suma_nada_o_aplica g (.actuar regla s t) with e | e <;> rw [e] at hh
  · exact absurd hh hn
  · simp [Grafo.aplicar] at hh
    rcases hh with hh | hh
    · rcases actuar_delta g regla s t with h0 | ⟨au, hc, _, _, h1⟩
      · rw [h0] at hh; cases hh
      · rw [h1] at hh; simp at hh; subst hh; exact ⟨hc, rfl, rfl⟩
    · exact absurd hh hn

/-- Una regla que nadie creó no actúa: el grafo queda igual. -/
theorem sin_autor_no_actua (g : Grafo) (regla : Ident) (s : Sujeto) (t : String)
    (hc : g.creador regla = none) : g.paso (.suma (.actuar regla s t)) = g := by
  apply sin_delta_no_cambia
  simp [OpSuma.delta, hc, Delta.nada]

/-- Una regla retirada deja de actuar: el grafo queda igual. Lo que propuso antes sigue ahí.

    DECISIÓN PENDIENTE: el principio 4 dice que una acción "se sostiene o cae como los demás
    (principio 7)". Falta decir si lo que una regla dejó dicho queda en duda cuando la regla
    se retira. Para eso el hecho tendría que decir qué regla lo produjo, y hoy no lo dice. -/
theorem retirada_no_actua (g : Grafo) (regla : Ident) (s : Sujeto) (t : String)
    (hr : g.retirado (.nodo regla)) : g.paso (.suma (.actuar regla s t)) = g := by
  apply sin_delta_no_cambia
  rcases actuar_delta g regla s t with h0 | ⟨_, _, _, hno, _⟩
  · exact h0
  · exact absurd hr hno

/-!
## Abierto

- **La regla está fuera de la red.** El principio 4 pide que lo que el sistema hace esté dicho
  en la misma red. Aquí la regla es un nodo, pero lo que hace (cuándo se dispara, qué
  comprueba, qué efecto tiene) lo pone quien llama a `actuar`. Lo mismo pasa con `Calculo` y
  con la comprobación de `pedir` (`Nivel2_Edicion.lean`): son funciones de Lean, no nodos.
  Para traducirlo hace falta un lenguaje de reglas interpretable dentro del grafo. Es la pieza
  más grande que falta, y depende de aprobar `docs/spec/abiertos/hooks.md`.
- **Corregir.** El principio 4 dice que el sistema detecta y corrige, y
  `docs/spec/principios/criterios.md` rechaza "un sistema que solo avisa y nunca puede
  corregir". Aquí una regla solo propone: sin una persona o un agente que acepte, nada
  declarado cambia. Si corregir exige declarar, hay que decir quién firma y dentro de qué
  alcance. Es de JP.
- **Qué regla produjo un hecho.** La propuesta la firma quien creó la regla, pero no dice
  cuál regla fue. `docs/spec/abiertos/hooks.md` pide registrar el resultado "con su origen".
- Disparador, condición, y las puertas de un hook.
-/

end SldbSpec
