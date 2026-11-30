/-
  Contrato del módulo Grafo.

  `docs/spec/mecanismos/modulos.md`: "Guarda nodos, relaciones y hechos, con su identidad, su
  autor y su origen, dentro de un store. Es solo significado. Entrega: crear, leer, cambiar y
  declarar retirado. No conoce fuentes ni árboles. No pone nombres."

  El contrato es de refinamiento. Una implementación tiene su propio estado (`S`), que puede
  ser una base de datos, archivos o lo que sea. Tiene que decir cómo se lee ese estado como
  un grafo del modelo (`ver`) y cómo aplica una operación (`paso`). Cumple el contrato si
  aplicar una operación y después mirar da lo mismo que mirar y después aplicar la operación
  en el modelo.

  Con eso, todo lo que está probado sobre el modelo vale para la implementación sin probarlo
  de nuevo. Y es lo que se puede comprobar con tests: correr la misma secuencia de operaciones
  en los dos lados y comparar.

  Este es el patrón que siguen los contratos de los demás módulos.
-/
import SldbSpec.Pasos
import SldbSpec.P1_Relaciones
import SldbSpec.P3_Identidad
import SldbSpec.P6_Autoria
import SldbSpec.P7_NadaSeBorra

namespace SldbSpec

/-- Una implementación del módulo Grafo sobre un estado `S`. -/
structure ModuloGrafo (S : Type) where
  /-- El estado recién creado. -/
  vacio : S
  /-- Cómo se lee el estado como grafo del modelo. -/
  ver : S → Grafo
  /-- Aplicar una operación. -/
  paso : S → Op → S

namespace ModuloGrafo

variable {S : Type}

/-- El contrato. -/
structure Cumple (m : ModuloGrafo S) : Prop where
  /-- Un store nuevo no trae nada: ni nodos, ni clases, ni tipos de relación. -/
  nace_vacio : m.ver m.vacio = Grafo.vacio
  /-- Aplicar y mirar es lo mismo que mirar y aplicar en el modelo. -/
  fiel : ∀ s op, m.ver (m.paso s op) = (m.ver s).paso op

/-- Una secuencia de operaciones. -/
def pasos (m : ModuloGrafo S) (s : S) : List Op → S
  | [] => s
  | op :: ops => m.pasos (m.paso s op) ops

/-- La fidelidad vale para secuencias enteras. -/
theorem ver_pasos (m : ModuloGrafo S) (h : m.Cumple) (s : S) (ops : List Op) :
    m.ver (m.pasos s ops) = (m.ver s).pasos ops := by
  induction ops generalizing s with
  | nil => rfl
  | cons op ops ih => simp only [pasos, Grafo.pasos]; rw [ih, h.fiel]

/-- Lo que se ve de cualquier estado alcanzable es lo que el modelo construye con las mismas
    operaciones desde el vacío. Es la propiedad que un test compara. -/
theorem ver_desde_vacio (m : ModuloGrafo S) (h : m.Cumple) (ops : List Op) :
    m.ver (m.pasos m.vacio ops) = Grafo.vacio.pasos ops := by
  rw [ver_pasos m h, h.nace_vacio]

/-! ## Lo que una implementación hereda del modelo -/

/-- Todo estado alcanzable se ve como un grafo bien formado. -/
theorem alcanzable_bien (m : ModuloGrafo S) (h : m.Cumple) (ops : List Op) :
    (m.ver (m.pasos m.vacio ops)).Bien := by
  rw [ver_desde_vacio m h]; exact pasos_bien _ vacio_bien ops

/-- En ningún estado alcanzable hay una declaración firmada por un cálculo. -/
theorem alcanzable_autoria (m : ModuloGrafo S) (h : m.Cumple) (ops : List Op) :
    (m.ver (m.pasos m.vacio ops)).autoriaBien := by
  rw [ver_desde_vacio m h]; exact desde_vacio_autoria ops

/-- En ningún estado alcanzable hay una relación sin quien la declaró. -/
theorem alcanzable_relsDeclaradas (m : ModuloGrafo S) (h : m.Cumple) (ops : List Op) :
    (m.ver (m.pasos m.vacio ops)).relsDeclaradas := by
  rw [ver_desde_vacio m h]; exact desde_vacio_relsDeclaradas ops

/-- Ninguna operación de la implementación quita un nodo. -/
theorem no_quita_nodos (m : ModuloGrafo S) (h : m.Cumple) (s : S) (op : Op) (i : Ident)
    (hi : i ∈ (m.ver s).nodos) : i ∈ (m.ver (m.paso s op)).nodos := by
  rw [h.fiel]; exact paso_nodos _ op i hi

/-- Ninguna operación de la implementación quita un hecho observado o declarado. -/
theorem no_quita_firmes (m : ModuloGrafo S) (h : m.Cumple) (s : S) (op : Op) (f : Hecho)
    (hm : f ∈ (m.ver s).hechos) (hf : f.firme = true) : f ∈ (m.ver (m.paso s op)).hechos := by
  rw [h.fiel]; exact paso_firmes _ op f hm hf

/-! ## El contrato se puede cumplir -/

/-- El modelo de referencia, visto como implementación de sí mismo. -/
def referencia : ModuloGrafo Grafo :=
  { vacio := Grafo.vacio, ver := id, paso := Grafo.paso }

theorem referencia_cumple : referencia.Cumple :=
  { nace_vacio := rfl, fiel := fun _ _ => rfl }

end ModuloGrafo

end SldbSpec
