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

/-- Toda acción tiene autor, y es quien creó la regla. -/
theorem actuar_autor (g : Grafo) (regla : Ident) (ef : Efecto) (s : Sujeto) (t : String)
    (h : Hecho) (hh : h ∈ (g.paso (.suma (.actuar regla ef s t))).hechos) (hn : h ∉ g.hechos) :
    g.creador regla = some h.autor ∧ h.como = ef.como ∧ h.sujeto = s := by
  simp only [Grafo.paso, Grafo.aplicar, OpSuma.delta] at hh
  split at hh
  · simp [Delta.nada] at hh; exact absurd hh hn
  · rename_i au hc
    split at hh
    · simp at hh
      rcases hh with rfl | hh
      · exact ⟨hc, rfl, rfl⟩
      · exact absurd hh hn
    · simp [Delta.nada] at hh; exact absurd hh hn

/-- Una regla que nadie creó no actúa. -/
theorem sin_autor_no_actua (g : Grafo) (regla : Ident) (ef : Efecto) (s : Sujeto) (t : String)
    (hc : g.creador regla = none) :
    (g.paso (.suma (.actuar regla ef s t))).hechos = g.hechos := by
  simp [Grafo.paso, Grafo.aplicar, OpSuma.delta, hc, Delta.nada]

/-- Una regla retirada deja de actuar. Lo que hizo antes sigue dicho (`paso_firmes`).

    DECISIÓN PENDIENTE: el principio 4 dice que una acción "se sostiene o cae como los demás
    (principio 7)". Falta decir si lo que una regla dejó dicho queda en duda cuando la regla
    se retira. -/
theorem retirada_no_actua (g : Grafo) (regla : Ident) (ef : Efecto) (s : Sujeto) (t : String)
    (hr : g.retirado (.nodo regla)) :
    (g.paso (.suma (.actuar regla ef s t))).hechos = g.hechos := by
  simp only [Grafo.paso, Grafo.aplicar, OpSuma.delta]
  split
  · simp [Delta.nada]
  · have : ¬ (g.existe s ∧ ¬ g.retirado (.nodo regla)) := fun ⟨_, h⟩ => h hr
    simp [this, Delta.nada]

/-- Una acción nunca deja un hecho declarado: a lo más propone. Sale de `Efecto`, que es una
    decisión pendiente (ver `Operaciones.lean`). -/
theorem actuar_no_declara (g : Grafo) (regla : Ident) (ef : Efecto) (s : Sujeto) (t : String) :
    ∀ h ∈ ((OpSuma.actuar regla ef s t).delta g).hechos, h.como ≠ .declarado := by
  intro h hh
  simp only [OpSuma.delta] at hh
  split at hh
  · simp [Delta.nada] at hh
  · split at hh
    · simp at hh; subst hh
      cases ef <;> simp [Efecto.como]
    · simp [Delta.nada] at hh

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
  corregir". Con `Efecto` como está, una acción calcula, observa o propone, y no declara.
  Si corregir exige declarar, hay que decir quién firma.
- **Quién firma lo calculado por una regla.** Aquí, quien creó la regla. El concilio propone
  que firme un cálculo y que el hecho enlace a la regla y a su autor.
- Disparador, condición, y las puertas de un hook.
-/

end SldbSpec
