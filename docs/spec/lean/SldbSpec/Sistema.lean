/-
  El sistema: los módulos juntos.

  Cada módulo cumple su contrato por separado. Este archivo toma implementaciones de todos,
  que cumplen sus contratos, y prueba lo que tiene que valer de extremo a extremo. Son los
  invariantes `E2E-n` de `docs/spec/modulos/extremo-a-extremo.md`.

  No hay aquí ninguna ley nueva. Todo sale de los contratos de los módulos. Si un invariante
  de extremo a extremo no se pudiera probar, faltaría una ley en algún contrato.

  El sistema no tiene un modelo propio: tiene un estado del disco (`W`) y un estado del grafo
  (`S`), y sus operaciones son las de los módulos (`OpSistema`).

  DECISIÓN PENDIENTE (JP): el documento con partes. Anclar un documento entero y recuperarlo
  por su estructura no tiene invariante aquí. Hay dos salidas, las dos de JP, y no se elige:
  (i) relaciones de estructura entre nodos: un anclar por parte y después relacionar, con un
      tipo de estructura que el núcleo no nombra;
  (ii) la estructura dentro del nodo.
  Ver `Modulos/Arboles.lean`.
-/
import SldbSpec.Modulos.Grafo
import SldbSpec.Modulos.Puertos
import SldbSpec.Modulos.Hallazgos
import SldbSpec.Modulos.Arboles
import SldbSpec.Modulos.Anclaje
import SldbSpec.Modulos.Proyeccion
import SldbSpec.Modulos.Consulta
import SldbSpec.Modulos.Sosten
import SldbSpec.Modulos.Accion

namespace SldbSpec

/-- Los módulos del kernel, juntos, sobre un mismo estado del disco y un mismo estado del
    grafo. -/
structure Sistema (W S Q A P D : Type) where
  disco : PuertoDisco W
  grafo : ModuloGrafo S
  arboles : ModuloArboles A P D
  reglas : Entorno
  anclaje : ModuloAnclaje W S
  proyeccion : ModuloProyeccion W S
  consulta : ModuloConsulta S Q Sujeto
  lenguaje : LenguajeReglas Q
  sosten : ModuloSosten S
  accion : ModuloAccion S

namespace Sistema

variable {W S Q A P D : Type}

/-- Todos los módulos cumplen su contrato. Cada uno da por cumplidos los de los que
    necesita. -/
structure Cumple (σ : Sistema W S Q A P D) : Prop where
  disco : σ.disco.Cumple
  grafo : σ.grafo.Cumple
  arboles : σ.arboles.Cumple
  anclaje : σ.anclaje.Cumple σ.disco σ.grafo σ.arboles σ.reglas
  proyeccion : σ.proyeccion.Cumple σ.disco σ.grafo σ.arboles σ.reglas σ.anclaje.resumen
  consulta : σ.consulta.Cumple σ.grafo σ.lenguaje.consulta
  lenguaje : σ.lenguaje.consulta.Bien
  sosten : σ.sosten.Cumple σ.grafo σ.consulta
  accion : σ.accion.Cumple σ.grafo σ.consulta σ.lenguaje

/-! ## E2E-1. Un cambio afuera llega adentro, baja por los apoyos y es local -/

/-- E2E-1. Se ancla una parte de un archivo. El archivo cambia en esa parte, de modo que la
    regla observa otra cosa, y se pide notar el cambio. Entonces:
    - el nodo queda como cambiado afuera, y Sostén lo ve caído;
    - todo lo que alcanza al nodo por apoyos queda en duda;
    - lo que no tiene camino hasta él queda en el mismo estado que antes. -/
theorem e2e_1 (σ : Sistema W S Q A P D) (h : σ.Cumple) (w w' : W) (s : S) (au au' : Autor)
    (donde regla c c' : String) (r : String → String) (hau : au.esCalculo = false)
    (hr : σ.reglas.reglas regla = some r)
    (hh : hallar σ.arboles (σ.disco.leer w) donde = .hay c)
    (hh' : hallar σ.arboles (σ.disco.leer w') donde = .hay c') (hdif : r c' ≠ r c) :
    let s1 := (σ.anclaje.anclar w s au donde regla).1
    ∃ n, n ∉ (σ.grafo.ver s).nodos ∧
      let s2 := (σ.anclaje.notar w' s1 au' n).1
      (σ.grafo.ver s2).cambiado n ∧ (σ.grafo.ver s2).caido n ∧
      (∀ apoyo x, (σ.grafo.ver s2).Alcanza apoyo x n → (σ.grafo.ver s2).enDuda apoyo x) ∧
      (∀ apoyo x e, ¬ (σ.grafo.ver s1).Alcanza apoyo x n →
        ((σ.grafo.ver s2).EnEstado apoyo x e ↔ (σ.grafo.ver s1).EnEstado apoyo x e)) := by
  intro s1
  obtain ⟨n, an, hn, hn1, _, hv, hnod, hdon, hcon, _, hreg, _⟩ :=
    ModuloAnclaje.anclar_en_el_grafo σ.anclaje σ.disco σ.grafo σ.arboles σ.reglas h.anclaje w s
      au donde regla c r hau hr hh
  refine ⟨n, hn, ?_⟩
  intro s2
  have hcomp : σ.anclaje.comprobar w' an = .vio (.cambio (σ.anclaje.resumen (r c'))) :=
    (h.anclaje.cambio_exacto w' an _).mpr
      ⟨r, c', by rw [hreg]; exact hr, by rw [hdon]; exact hh', by rw [hcon]; exact hdif, rfl⟩
  have ⟨hd, _⟩ := h.anclaje.nota_cambio w' s1 au' n an _ hv hcomp
  have hcam : (σ.grafo.ver s2).cambiado n :=
    ModuloAnclaje.deja_cambiado σ.grafo s1 s2 au' n _ an hv hn1 hd
  refine ⟨hcam, Or.inl hcam, fun apoyo x hx => ⟨n, hx, Or.inl hcam⟩, ?_⟩
  intro apoyo x e hno
  obtain ⟨i, t, _, he⟩ := hd
  have hcon : ((σ.grafo.ver s1).con i t).IgualSinCalculados (σ.grafo.ver s1) :=
    ⟨fun _ => Iff.rfl, fun _ _ => Iff.rfl⟩
  have hno' : ¬ ((σ.grafo.ver s1).con i t).Alcanza apoyo x n :=
    fun hx => hno ((alcanza_igual hcon apoyo x n).mp hx)
  have hloc := cambio_es_local_para_el_estado ((σ.grafo.ver s1).con i t) au' n
    (some (σ.anclaje.resumen (r c'))) apoyo x hno' e
  have hig := he.igualSinCalculados
  constructor
  · intro hx
    exact enEstado_de hcon apoyo x e (hloc.mp (enEstado_de hig.symm apoyo x e hx))
  · intro hx
    exact enEstado_de hig apoyo x e (hloc.mpr (enEstado_de hcon.symm apoyo x e hx))

/-! ## E2E-2. Un cambio en otra parte no hace nada adentro -/

/-- E2E-2. Un nodo está anclado a una parte. El archivo cambia, y lo que el "dónde" del ancla
    halla sigue teniendo un contenido en que la regla observa lo mismo. Se pide notar el
    cambio. Entonces lo que se ve del grafo queda exactamente igual, y el reporte dice "no
    hacía falta". -/
theorem e2e_2 (σ : Sistema W S Q A P D) (h : σ.Cumple) (w' : W) (s : S) (au : Autor)
    (n : Ident) (an : Ancla) (r : String → String) (c' : String)
    (hv : (σ.grafo.ver s).anclaVigente n = some an) (hr : σ.reglas.reglas an.regla = some r)
    (hh' : hallar σ.arboles (σ.disco.leer w') an.donde = .hay c')
    (hmismo : r c' = r an.contenido) :
    σ.grafo.ver (σ.anclaje.notar w' s au n).1 = σ.grafo.ver s ∧
    (σ.anclaje.notar w' s au n).2.resultado = .noHaciaFalta :=
  ModuloAnclaje.igual_no_es_cambio σ.anclaje σ.disco σ.grafo σ.arboles σ.reglas h.anclaje w' s
    au n an r c' hv hr hh' hmismo

/-- E2E-2, dicho con el archivo. Si la fuente del ancla pasa de `t` a `t'` y la dirección del
    ancla aguanta ese cambio (`ModuloArboles.Aguanta`), buscar el "dónde" halla el mismo
    contenido, y vale E2E-2.

    HALLAZGO: que la dirección aguante un cambio en otra parte no sale del contrato de
    Árboles. Es una propiedad de cada lenguaje (`ModuloArboles.DireccionesEstables`). Con
    direcciones por posición, un cambio en otra parte puede mover la dirección, y entonces el
    sensor dice "cambió". -/
theorem e2e_2_con_el_archivo (σ : Sistema W S Q A P D) (h : σ.Cumple) (w w' : W) (s : S)
    (au : Autor) (n : Ident) (an : Ancla) (r : String → String) (f t t' : String) (d : D)
    (hv : (σ.grafo.ver s).anclaVigente n = some an) (hr : σ.reglas.reglas an.regla = some r)
    (hh : hallar σ.arboles (σ.disco.leer w) an.donde = .hay an.contenido)
    (hl : σ.arboles.lugar an.donde = some (f, d)) (ht : σ.disco.leer w f = .hay t)
    (ht' : σ.disco.leer w' f = .hay t') (hag : σ.arboles.Aguanta t t' d) :
    σ.grafo.ver (σ.anclaje.notar w' s au n).1 = σ.grafo.ver s ∧
    (σ.anclaje.notar w' s au n).2.resultado = .noHaciaFalta :=
  e2e_2 σ h w' s au n an r an.contenido hv hr
    (hallar_aguanta σ.arboles (σ.disco.leer w) (σ.disco.leer w') an.donde an.contenido f t t' d
      hh hl ht ht' hag) rfl

/-! ## E2E-3. Lo que entró sale igual -/

/-- E2E-3. Se ancla una parte y se saca por la proyección original: sale el contenido exacto
    que se vio. -/
theorem e2e_3 (σ : Sistema W S Q A P D) (h : σ.Cumple) (w : W) (s : S) (au : Autor)
    (donde regla c : String) (r : String → String) (hau : au.esCalculo = false)
    (hr : σ.reglas.reglas regla = some r)
    (hh : hallar σ.arboles (σ.disco.leer w) donde = .hay c) :
    ∃ n, n ∉ (σ.grafo.ver s).nodos ∧
      σ.proyeccion.sacar (σ.anclaje.anclar w s au donde regla).1 n = some c := by
  obtain ⟨n, an, hn, _, _, hv, _, _, hcon, _⟩ :=
    ModuloAnclaje.anclar_en_el_grafo σ.anclaje σ.disco σ.grafo σ.arboles σ.reglas h.anclaje w s
      au donde regla c r hau hr hh
  refine ⟨n, hn, ?_⟩
  rw [h.proyeccion.saca_lo_visto, hv]
  simp [hcon]

/-! ## E2E-4. Editar cambia solo esa parte, y después todo está igual -/

/-- E2E-4. Se edita un nodo anclado y el archivo no cambió desde que se vio. Entonces:
    - el archivo queda con solo esa parte cambiada: lo de antes y lo de después quedan como
      estaban;
    - las demás fuentes dicen lo mismo que antes;
    - sacar el nodo da el contenido nuevo, y el nodo no queda como cambiado afuera;
    - comprobar el ancla nueva contra el disco de después contesta "igual". -/
theorem e2e_4 (σ : Sistema W S Q A P D) (h : σ.Cumple) (w : W) (s : S) (au : Autor)
    (n : Ident) (nuevo : String) (an : Ancla) (f : String) (a : A) (p : P)
    (r : String → String) (hau : au.esCalculo = false) (hn : n ∈ (σ.grafo.ver s).nodos)
    (hv : (σ.grafo.ver s).anclaVigente n = some an)
    (hu : ubicar σ.arboles (σ.disco.leer w) an.donde = some (f, a, p))
    (hc : σ.arboles.contenido a p = an.contenido) (hr : σ.reglas.reglas an.regla = some r)
    (hver : ModuloProyeccion.verifica σ.arboles an.donde (σ.arboles.reemplazar a p nuevo) nuevo = true)
    (hok : (σ.disco.escribir w f (σ.arboles.reemplazar a p nuevo)).2 = .listo) :
    let x := σ.proyeccion.editar w s au n nuevo
    (∃ ahora pre post, σ.disco.leer w f = .hay ahora ∧ ahora = pre ++ an.contenido ++ post ∧
      σ.disco.leer x.1 f = .hay (pre ++ nuevo ++ post)) ∧
    (∀ f', f' ≠ f → σ.disco.leer x.1 f' = σ.disco.leer w f') ∧
    σ.proyeccion.sacar x.2.1 n = some nuevo ∧
    ¬ (σ.grafo.ver x.2.1).cambiado n ∧
    (∃ an', (σ.grafo.ver x.2.1).anclaVigente n = some an' ∧
      σ.anclaje.comprobar x.1 an' = .vio .igual) ∧
    x.2.2.2.resultado = .seHizo := by
  intro x
  have hesc := h.proyeccion.escribe_sobre_lo_visto w s au n nuevo an f a p r hau hv hu hc hr
    hver hok
  have hdisco := ModuloProyeccion.editar_en_el_disco σ.proyeccion σ.disco h.disco σ.grafo
    σ.arboles σ.reglas σ.anclaje.resumen h.proyeccion w s au n nuevo an f a p r hau hv hu hc hr
    hver hok
  obtain ⟨ahora, pre, post, ht, hpart, hed⟩ :=
    ModuloProyeccion.editar_conserva_lo_ajeno σ.proyeccion σ.disco σ.grafo σ.arboles
      h.arboles σ.reglas σ.anclaje.resumen h.proyeccion w s au n nuevo an f a p r hau hv hu hc
      hr hver hok
  have htexto : σ.arboles.reemplazar a p nuevo = pre ++ nuevo ++ post := by
    have := hesc.2.1
    rw [hed] at this
    injection this with _ e
    exact e.symm
  have hre := ModuloProyeccion.editar_reancla σ.proyeccion σ.disco σ.grafo σ.arboles σ.reglas
    σ.anclaje.resumen h.proyeccion w s au n nuevo an f a p r hau hn hv hu hc hr hver hok
  obtain ⟨_, ⟨an', hv', _, hdon, hcon, _, hreg⟩, _⟩ :=
    ModuloAnclaje.deja_reanclado σ.grafo s x.2.1 au n an.donde nuevo _ an.regla "edición" hn hau
      hesc.2.2.1
  refine ⟨⟨ahora, pre, post, ht, hpart, by rw [← htexto]; exact hdisco.1⟩, hdisco.2.1, hre.2.1,
    hre.2.2, ⟨an', hv', ?_⟩, hesc.2.2.2⟩
  exact (h.anclaje.igual_exacto x.1 an').mpr
    ⟨r, nuevo, by rw [hreg]; exact hr, by rw [hdon]; exact hdisco.2.2, by rw [hcon]⟩

/-! ## E2E-5. Si otro cambió la misma parte, hay choque y no pasa nada -/

/-- E2E-5. Se edita un nodo anclado y otro cambió la misma parte. Entonces editar contesta
    choque, con lo que hay ahora; no se escribe nada en ninguna fuente; lo que se ve del grafo
    queda igual; y el reporte dice "no se hizo" con al menos un aviso. -/
theorem e2e_5 (σ : Sistema W S Q A P D) (h : σ.Cumple) (w : W) (s : S) (au : Autor)
    (n : Ident) (nuevo : String) (an : Ancla) (f : String) (a : A) (p : P)
    (hau : au.esCalculo = false) (hv : (σ.grafo.ver s).anclaVigente n = some an)
    (hu : ubicar σ.arboles (σ.disco.leer w) an.donde = some (f, a, p))
    (hc : σ.arboles.contenido a p ≠ an.contenido) :
    let x := σ.proyeccion.editar w s au n nuevo
    x.2.2.1 = .choque nuevo (some (σ.arboles.contenido a p)) ∧
    (∀ f', σ.disco.leer x.1 f' = σ.disco.leer w f') ∧
    σ.grafo.ver x.2.1 = σ.grafo.ver s ∧
    x.2.2.2.resultado = .noSeHizo ∧ x.2.2.2.avisos ≠ [] := by
  intro x
  have hne := h.proyeccion.choca_si_cambio w s au n nuevo an f a p hau hv hu hc
  exact ⟨hne.2.1,
    fun f' => ModuloProyeccion.no_escribe_no_toca_el_disco σ.disco h.disco σ.grafo w s x _ hne f',
    hne.2.2.1, hne.2.2.2, (h.proyeccion.editar_reporta w s au n nuevo).no_callado hne.2.2.2⟩

/-! ## E2E-6. Una regla guardada propone, con la firma de quien la creó -/

/-- E2E-6. Una regla guardada en el grafo tiene una condición que halla un nodo. En un estado
    listo, ejecutarla deja una propuesta nueva sobre ese nodo, firmada por quien creó la
    regla, con el texto de la regla. Y preguntar no dispara nada: después de cualquier
    pregunta a Consulta o a Sostén los hechos son los mismos. -/
theorem e2e_6 (σ : Sistema W S Q A P D) (h : σ.Cumple) (s : S) (hl : σ.consulta.listo s)
    (regla : Ident) (q : Q) (hq : σ.lenguaje.consulta.guardada (σ.grafo.ver s) regla = some q)
    (x : Sujeto) (hx : x ∈ (σ.lenguaje.consulta.modelo q (σ.grafo.ver s)).hallado)
    (au : Autor) (hau : (σ.grafo.ver s).creador regla = some au)
    (hex : (σ.grafo.ver s).existe x) (q' : Q) (apoyo n : Ident) :
    (∃ nuevos, (σ.grafo.ver (σ.accion.ejecutar s regla).1).hechos =
        nuevos ++ (σ.grafo.ver s).hechos ∧
      ∃ f ∈ nuevos, f.sujeto = x ∧ f.como = .propuesto ∧ f.autor = au ∧
        f.dice = .texto (σ.lenguaje.dice q)) ∧
    (σ.grafo.ver (σ.consulta.preguntar s q').1).hechos = (σ.grafo.ver s).hechos ∧
    (σ.grafo.ver (σ.consulta.evaluar s q').1).hechos = (σ.grafo.ver s).hechos ∧
    (σ.grafo.ver (σ.sosten.estado s apoyo n).1).hechos = (σ.grafo.ver s).hechos :=
  have hp := ModuloAccion.preguntar_no_dispara σ.grafo σ.consulta σ.lenguaje.consulta σ.sosten
    h.consulta h.sosten s q' apoyo n
  ⟨ModuloAccion.listo_actua σ.accion σ.grafo σ.consulta σ.lenguaje h.accion s hl regla q hq x
    hx au hau hex, hp.1, hp.2.1, hp.2.2.1⟩

/-! ## E2E-7. Nada firme se pierde y ninguna identidad se reutiliza -/

/-- Las operaciones del sistema, como conjunto cerrado: las de todos los módulos, y el afuera
    que cambia sin pedir permiso. -/
inductive OpSistema (W Q : Type) where
  | grafo (op : Op)
  | anclar (au : Autor) (donde regla : String)
  | notar (au : Autor) (n : Ident)
  | reanclar (au : Autor) (n : Ident) (donde regla motivo : String)
  | editar (au : Autor) (n : Ident) (nuevo : String)
  | ejecutar (regla : Ident)
  | preguntar (q : Q)
  | evaluar (q : Q)
  | preparar
  | estado (apoyo n : Ident)
  | dependeDe (apoyo n : Ident)
  | dependientes (apoyo a : Ident)
  /-- El afuera cambia: el disco pasa a ser otro. -/
  | afuera (w : W)

/-- Un paso del sistema. -/
def paso (σ : Sistema W S Q A P D) (x : W × S) : OpSistema W Q → W × S
  | .grafo op => (x.1, σ.grafo.paso x.2 op)
  | .anclar au donde regla => (x.1, (σ.anclaje.anclar x.1 x.2 au donde regla).1)
  | .notar au n => (x.1, (σ.anclaje.notar x.1 x.2 au n).1)
  | .reanclar au n donde regla motivo =>
    (x.1, (σ.anclaje.reanclar x.1 x.2 au n donde regla motivo).1)
  | .editar au n nuevo =>
    ((σ.proyeccion.editar x.1 x.2 au n nuevo).1, (σ.proyeccion.editar x.1 x.2 au n nuevo).2.1)
  | .ejecutar regla => (x.1, (σ.accion.ejecutar x.2 regla).1)
  | .preguntar q => (x.1, (σ.consulta.preguntar x.2 q).1)
  | .evaluar q => (x.1, (σ.consulta.evaluar x.2 q).1)
  | .preparar => (x.1, σ.consulta.preparar x.2)
  | .estado apoyo n => (x.1, (σ.sosten.estado x.2 apoyo n).1)
  | .dependeDe apoyo n => (x.1, (σ.sosten.dependeDe x.2 apoyo n).1)
  | .dependientes apoyo a => (x.1, (σ.sosten.dependientes x.2 apoyo a).1)
  | .afuera w => (w, x.2)

/-- Una secuencia de pasos del sistema. -/
def pasos (σ : Sistema W S Q A P D) (x : W × S) : List (OpSistema W Q) → W × S
  | [] => x
  | o :: os => σ.pasos (σ.paso x o) os

/-- Las cuatro formas en que un paso del sistema puede cambiar lo que se ve del grafo: no
    cambia; deja lo que deja una operación de Anclaje; deja lo que deja una operación de
    Grafo; o deja las propuestas de una regla. -/
inductive Avanza (G : ModuloGrafo S) (s s' : S) : Prop where
  | igual : G.ver s' = G.ver s → Avanza G s s'
  | ancla (o : OpAncla) : G.Deja s s' (fun g => g.pasoAncla o) → Avanza G s s'
  | grafo (op : Op) : G.Deja s s' (fun g => g.paso op) → Avanza G s s'
  | regla (regla : Ident) (t : String) (ss : List Sujeto) :
      G.ver s' = (G.ver s).actuarSobre regla t ss → Avanza G s s'

/-- Todo paso del sistema avanza de una de esas cuatro formas. Aquí se usa cada ley de cada
    contrato que dice qué queda en el grafo. -/
theorem paso_avanza (σ : Sistema W S Q A P D) (h : σ.Cumple) (x : W × S) (o : OpSistema W Q) :
    Avanza σ.grafo x.2 (σ.paso x o).2 := by
  cases o with
  | grafo op =>
    obtain ⟨i, t, hl, he, _, _⟩ := h.grafo.fiel x.2 op
    exact .grafo op ⟨i, t, hl, he⟩
  | anclar au donde regla =>
    cases hr : σ.reglas.reglas regla with
    | none => exact .igual (h.anclaje.no_ancla_a_ciegas x.1 x.2 au donde regla (Or.inl hr)).1
    | some r =>
      cases hau : au.esCalculo with
      | true =>
        exact .igual (h.anclaje.no_ancla_a_ciegas x.1 x.2 au donde regla (Or.inr (Or.inr hau))).1
      | false =>
        cases hh : hallar σ.arboles (σ.disco.leer x.1) donde with
        | hay c =>
          exact .ancla (.anclar au donde c (σ.anclaje.resumen (r c)) regla)
            (h.anclaje.ancla_lo_visto x.1 x.2 au donde regla r c hr hh hau).1
        | noHay =>
          exact .igual (h.anclaje.no_ancla_a_ciegas x.1 x.2 au donde regla
            (Or.inr (Or.inl (fun c hc => by rw [hh] at hc; cases hc)))).1
        | noPude mo =>
          exact .igual (h.anclaje.no_ancla_a_ciegas x.1 x.2 au donde regla
            (Or.inr (Or.inl (fun c hc => by rw [hh] at hc; cases hc)))).1
  | notar au n =>
    cases hv : (σ.grafo.ver x.2).anclaVigente n with
    | none => exact .igual (h.anclaje.nota_sin_ancla x.1 x.2 au n hv).1
    | some an =>
      cases hc : σ.anclaje.comprobar x.1 an with
      | noSeMiro a as => exact .igual (h.anclaje.nota_sin_mirar x.1 x.2 au n an a as hv hc).1
      | vio v =>
        cases v with
        | igual => exact .igual (h.anclaje.nota_igual x.1 x.2 au n an hv hc).1
        | cambio hu =>
          exact .ancla (.notarCambio au n (some hu))
            (h.anclaje.nota_cambio x.1 x.2 au n an hu hv hc).1
        | desaparecio =>
          exact .ancla (.notarCambio au n none) (h.anclaje.nota_desaparicion x.1 x.2 au n an hv hc).1
  | reanclar au n donde regla motivo =>
    cases hr : σ.reglas.reglas regla with
    | none =>
      exact .igual (h.anclaje.no_reancla_a_ciegas x.1 x.2 au n donde regla motivo (Or.inl hr)).1
    | some r =>
      cases hau : au.esCalculo with
      | true =>
        exact .igual (h.anclaje.no_reancla_a_ciegas x.1 x.2 au n donde regla motivo
          (Or.inr (Or.inr (Or.inl hau)))).1
      | false =>
        by_cases hn : n ∈ (σ.grafo.ver x.2).nodos
        · cases hh : hallar σ.arboles (σ.disco.leer x.1) donde with
          | hay c =>
            exact .ancla (.reanclar au n donde c (σ.anclaje.resumen (r c)) regla motivo)
              (h.anclaje.reancla_lo_visto x.1 x.2 au n donde regla motivo r c hr hh hau hn).1
          | noHay =>
            exact .igual (h.anclaje.no_reancla_a_ciegas x.1 x.2 au n donde regla motivo
              (Or.inr (Or.inl (fun c hc => by rw [hh] at hc; cases hc)))).1
          | noPude mo =>
            exact .igual (h.anclaje.no_reancla_a_ciegas x.1 x.2 au n donde regla motivo
              (Or.inr (Or.inl (fun c hc => by rw [hh] at hc; cases hc)))).1
        · exact .igual (h.anclaje.no_reancla_a_ciegas x.1 x.2 au n donde regla motivo
            (Or.inr (Or.inr (Or.inr hn)))).1
  | editar au n nuevo =>
    show Avanza σ.grafo x.2 (σ.proyeccion.editar x.1 x.2 au n nuevo).2.1
    cases hau : au.esCalculo with
    | true => exact .igual (h.proyeccion.calculo_no_edita x.1 x.2 au n nuevo hau).2.2.1
    | false =>
      cases hv : (σ.grafo.ver x.2).anclaVigente n with
      | none => exact .igual (h.proyeccion.sin_ancla x.1 x.2 au n nuevo hv).2.2.1
      | some an =>
        cases hu : ubicar σ.arboles (σ.disco.leer x.1) an.donde with
        | none =>
          cases hh : hallar σ.arboles (σ.disco.leer x.1) an.donde with
          | noHay => exact .igual (h.proyeccion.choca_si_falta x.1 x.2 au n nuevo an hau hv hh).2.2.1
          | noPude mo =>
            exact .igual (h.proyeccion.no_escribe_a_ciegas x.1 x.2 au n nuevo an mo hau hv hh).2.2.1
          | hay c =>
            obtain ⟨f, a, p, hu'⟩ := hallar_ubicar σ.arboles _ _ c hh
            rw [hu] at hu'; cases hu'
        | some fap =>
          obtain ⟨f, a, p⟩ := fap
          by_cases hc : σ.arboles.contenido a p = an.contenido
          · cases hr : σ.reglas.reglas an.regla with
            | none =>
              exact .igual (h.proyeccion.sin_regla x.1 x.2 au n nuevo an f a p hau hv hu hc hr).2.2.1
            | some r =>
              cases hver : ModuloProyeccion.verifica σ.arboles an.donde (σ.arboles.reemplazar a p nuevo) nuevo with
              | false =>
                exact .igual (h.proyeccion.no_verifica x.1 x.2 au n nuevo an f a p r hau hv hu hc
                  hr hver).2.2.1
              | true =>
                cases hok : (σ.disco.escribir x.1 f (σ.arboles.reemplazar a p nuevo)).2 with
                | listo =>
                  exact .ancla
                    (.reanclar au n an.donde nuevo (σ.anclaje.resumen (r nuevo)) an.regla "edición")
                    (h.proyeccion.escribe_sobre_lo_visto x.1 x.2 au n nuevo an f a p r hau hv hu
                      hc hr hver hok).2.2.1
                | noPude mo =>
                  exact .igual (h.proyeccion.puerto_no_pudo x.1 x.2 au n nuevo an f a p r mo hau
                    hv hu hc hr hver hok).2.2.1
          · exact .igual (h.proyeccion.choca_si_cambio x.1 x.2 au n nuevo an f a p hau hv hu hc).2.2.1
  | ejecutar regla =>
    cases hq : σ.lenguaje.consulta.guardada (σ.grafo.ver x.2) regla with
    | none => exact .igual (h.accion.sin_regla x.2 regla hq)
    | some q =>
      obtain ⟨ss, e, _, _⟩ := h.accion.con_regla x.2 regla q hq
      exact .regla regla _ ss e
  | preguntar q => exact .igual (h.consulta.preguntar_no_cambia x.2 q)
  | evaluar q => exact .igual (h.consulta.evaluar_no_cambia x.2 q)
  | preparar => exact .igual (h.consulta.preparar_no_cambia x.2)
  | estado apoyo n => exact .igual (h.sosten.estado_no_cambia x.2 apoyo n)
  | dependeDe apoyo n => exact .igual (h.sosten.dependeDe_no_cambia x.2 apoyo n)
  | dependientes apoyo a => exact .igual (h.sosten.dependientes_no_cambia x.2 apoyo a)
  | afuera w => exact .igual rfl

/-- Lo que deja una operación de Anclaje en los nodos: los de antes, y a lo más el que estaba
    libre. -/
theorem pasoAncla_nodos (g : Grafo) (o : OpAncla) :
    (∀ j ∈ g.nodos, j ∈ (g.pasoAncla o).nodos) ∧
    (∀ j ∈ (g.pasoAncla o).nodos, j ∈ g.nodos ∨ j = g.siguiente) := by
  cases o with
  | anclar au d c hu r =>
    cases hau : au.esCalculo with
    | true =>
      simp only [Grafo.pasoAncla, calculo_no_ancla g au d c hu r hau]
      exact ⟨fun _ hj => hj, fun _ hj => Or.inl hj⟩
    | false =>
      simp only [Grafo.pasoAncla, anclar_eq g au d c hu r hau]
      exact ⟨fun j hj => List.mem_cons_of_mem _ hj, fun j hj => by
        rcases List.mem_cons.mp hj with e | e
        · exact Or.inr e
        · exact Or.inl e⟩
  | notarCambio au n hu =>
    simp only [Grafo.pasoAncla, (notarCambio_solo_observa g au n hu).1]
    exact ⟨fun _ hj => hj, fun _ hj => Or.inl hj⟩
  | reanclar au n d c hu r m =>
    by_cases hc : n ∈ g.nodos ∧ au.esCalculo = false
    · simp only [Grafo.pasoAncla, reanclar_eq g au n d c hu r m hc.1 hc.2]
      exact ⟨fun _ hj => hj, fun _ hj => Or.inl hj⟩
    · simp only [Grafo.pasoAncla, Grafo.reanclar, hc, ite_false]
      exact ⟨fun _ hj => hj, fun _ hj => Or.inl hj⟩

/-- Lo que se conserva cuando lo que queda es lo que deja una función del modelo que no quita
    hechos firmes ni nodos, y que solo agrega el nodo libre. -/
theorem deja_conserva (G : ModuloGrafo S) (s s' : S) (f : Grafo → Grafo)
    (hd : G.Deja s s' f)
    (hf : ∀ g x, x ∈ g.hechos → x.firme = true → x ∈ (f g).hechos)
    (hn : ∀ g j, j ∈ g.nodos → j ∈ (f g).nodos)
    (hnu : ∀ g j, j ∈ (f g).nodos → j ∈ g.nodos ∨ j = g.siguiente) :
    (∀ x ∈ (G.ver s).hechos, x.firme = true → x ∈ (G.ver s').hechos) ∧
    (∀ j ∈ (G.ver s).nodos, j ∈ (G.ver s').nodos) ∧
    (∀ j ∈ (G.ver s').nodos, j ∉ (G.ver s).nodos → ¬ (G.ver s).usa j) := by
  obtain ⟨i, t, hl, he⟩ := hd
  refine ⟨?_, ?_, ?_⟩
  · intro x hx hfi
    obtain ⟨x', hx', c⟩ := he.hechos_ida x (hf ((G.ver s).con i t) x hx hfi)
    have hnc : x.como ≠ .calculado := by simpa using firme_no_calculado x hfi
    rw [x.corresponde_id.unico c hnc]
    exact hx'
  · intro j hj
    exact he.nodos_ida j (hn ((G.ver s).con i t) j hj)
  · intro j hj hno
    obtain ⟨k, hk, rfl⟩ := he.nodos_vuelta j hj
    rcases hnu ((G.ver s).con i t) k hk with e | e
    · exact absurd e hno
    · have hki : k = i := e
      subst hki
      rintro (y | ⟨r, hr, y⟩)
      · exact hl.nodo y
      · exact hl.relacion r hr y

/-- Lo que se conserva en todo paso del sistema. -/
theorem avanza_conserva (G : ModuloGrafo S) (s s' : S) (ha : Avanza G s s') :
    (∀ x ∈ (G.ver s).hechos, x.firme = true → x ∈ (G.ver s').hechos) ∧
    (∀ j ∈ (G.ver s).nodos, j ∈ (G.ver s').nodos) ∧
    (∀ j ∈ (G.ver s').nodos, j ∉ (G.ver s).nodos → ¬ (G.ver s).usa j) := by
  cases ha with
  | igual e => rw [e]; exact ⟨fun _ hx _ => hx, fun _ hj => hj, fun _ hj hno => absurd hj hno⟩
  | ancla o hd =>
    exact deja_conserva G s s' _ hd (fun g x hx hf => pasoAncla_firmes g o x hx hf)
      (fun g => (pasoAncla_nodos g o).1) (fun g => (pasoAncla_nodos g o).2)
  | grafo op hd =>
    exact deja_conserva G s s' _ hd (fun g x hx hf => paso_firmes g op x hx hf)
      (fun g j hj => paso_nodos g op j hj) (fun g j hj => paso_nodos_de g op j hj)
  | regla regla t ss e =>
    have sp := actuarSobre_solo_propuso (G.ver s) regla t ss
    obtain ⟨nuevos, en, _, _⟩ := sp.hechos
    rw [e]
    exact ⟨fun x hx _ => by rw [en]; exact List.mem_append_right _ hx,
      fun j hj => by rw [sp.nodos]; exact hj,
      fun j hj hno => by rw [sp.nodos] at hj; exact absurd hj hno⟩

/-- E2E-7, un paso. En cualquier operación de cualquier módulo: ningún hecho observado o
    declarado se pierde; ningún nodo se pierde; y todo nodo nuevo lleva una identidad que no
    era de ningún nodo ni de ninguna relación. -/
theorem e2e_7_paso (σ : Sistema W S Q A P D) (h : σ.Cumple) (x : W × S) (o : OpSistema W Q) :
    (∀ f ∈ (σ.grafo.ver x.2).hechos, f.firme = true → f ∈ (σ.grafo.ver (σ.paso x o).2).hechos) ∧
    (∀ j ∈ (σ.grafo.ver x.2).nodos, j ∈ (σ.grafo.ver (σ.paso x o).2).nodos) ∧
    (∀ j ∈ (σ.grafo.ver (σ.paso x o).2).nodos, j ∉ (σ.grafo.ver x.2).nodos →
      ¬ (σ.grafo.ver x.2).usa j) :=
  avanza_conserva σ.grafo x.2 _ (paso_avanza σ h x o)

/-- E2E-7. En cualquier secuencia de operaciones de cualquier módulo, y cambie como cambie el
    afuera entre medio, ningún hecho observado o declarado se pierde y ningún nodo se
    pierde. Con el paso de arriba: una identidad, una vez usada, no vuelve a quedar libre, y
    ningún nodo nuevo toma una usada. -/
theorem e2e_7 (σ : Sistema W S Q A P D) (h : σ.Cumple) (x : W × S)
    (os : List (OpSistema W Q)) :
    (∀ f ∈ (σ.grafo.ver x.2).hechos, f.firme = true → f ∈ (σ.grafo.ver (σ.pasos x os).2).hechos) ∧
    (∀ j ∈ (σ.grafo.ver x.2).nodos, j ∈ (σ.grafo.ver (σ.pasos x os).2).nodos) := by
  induction os generalizing x with
  | nil => exact ⟨fun _ hf _ => hf, fun _ hj => hj⟩
  | cons o os ih =>
    have hp := e2e_7_paso σ h x o
    have hi := ih (σ.paso x o)
    exact ⟨fun f hf hfi => hi.1 f (hp.1 f hf hfi) hfi, fun j hj => hi.2 j (hp.2.1 j hj)⟩

/-! ## E2E-8. Lo calculado se borra y se rehace, y ninguna respuesta cambia -/

/-- E2E-8. Después de borrar lo calculado, o de rehacerlo con cualquier cálculo:
    - lo observado, lo declarado y lo propuesto son los mismos, y las relaciones también;
    - las anclas son las mismas, y los nodos que cambiaron afuera son los mismos;
    - el estado de cada nodo y si cayó son los mismos, y Sostén contesta lo mismo;
    - la consulta guardada en cada nodo es la misma. -/
theorem e2e_8 (σ : Sistema W S Q A P D) (h : σ.Cumple) (s : S) (cal : Calculo) (op : Op)
    (hop : op = .limpiarCalculados ∨ op = .recalcular cal) :
    let s' := σ.grafo.paso s op
    (σ.grafo.ver s').IgualSinCalculados (σ.grafo.ver s) ∧
    (∀ a, a ∈ (σ.grafo.ver s').anclas ↔ a ∈ (σ.grafo.ver s).anclas) ∧
    (∀ n, (σ.grafo.ver s').caido n ↔ (σ.grafo.ver s).caido n) ∧
    (∀ apoyo n e, (σ.grafo.ver s').EnEstado apoyo n e ↔ (σ.grafo.ver s).EnEstado apoyo n e) ∧
    (∀ apoyo n e e' c c', (σ.sosten.estado s apoyo n).2 = .sabido e c →
      (σ.sosten.estado s' apoyo n).2 = .sabido e' c' → e = e' ∧ c = c') := by
  intro s'
  obtain ⟨i, t, _, he, _, _⟩ := h.grafo.fiel s op
  have hcon : ((σ.grafo.ver s).con i t).IgualSinCalculados (σ.grafo.ver s) :=
    ⟨fun _ => Iff.rfl, fun _ _ => Iff.rfl⟩
  have hig : (σ.grafo.ver s').IgualSinCalculados (σ.grafo.ver s) := by
    refine he.igualSinCalculados.symm.trans (Grafo.IgualSinCalculados.trans ?_ hcon)
    rcases hop with rfl | rfl
    · exact limpiar_igual _
    · exact recalcular_igual _ _
  exact ⟨hig, anclas_igual hig, caido_igual hig,
    fun apoyo n e => ⟨enEstado_de hig apoyo n e, enEstado_de hig.symm apoyo n e⟩,
    fun apoyo n e e' c c' h1 h2 =>
      ModuloSosten.estado_se_rehace_igual σ.sosten σ.grafo σ.consulta h.sosten h.grafo s cal op
        hop apoyo n e e' c c' h1 h2⟩

/-! ## E2E-9. Ningún "no se hizo" ni "no se pudo mirar" queda sin su porqué -/

/-- E2E-9, las operaciones. Toda operación de Grafo, Anclaje, Proyección y Acción reporta
    bien: todo aviso dice qué pasó, y un "no se hizo" trae al menos un aviso. -/
theorem e2e_9_operaciones (σ : Sistema W S Q A P D) (h : σ.Cumple) (w : W) (s : S) (op : Op)
    (au : Autor) (n : Ident) (donde regla motivo nuevo : String) (r : Ident) :
    (σ.grafo.reporte s op).Bien ∧
    (σ.anclaje.anclar w s au donde regla).2.Bien ∧
    (σ.anclaje.notar w s au n).2.Bien ∧
    (σ.anclaje.reanclar w s au n donde regla motivo).2.Bien ∧
    (σ.proyeccion.editar w s au n nuevo).2.2.2.Bien ∧
    (σ.accion.ejecutar s r).2.Bien :=
  ⟨ModuloGrafo.reporta_bien σ.grafo h.grafo s op, h.anclaje.anclar_reporta w s au donde regla,
    h.anclaje.notar_reporta w s au n, h.anclaje.reanclar_reporta w s au n donde regla motivo,
    h.proyeccion.editar_reporta w s au n nuevo, h.accion.reporta_bien s r⟩

/-- E2E-9, las lecturas. Comprobar, evaluar una condición y el estado de un nodo o contestan
    lo que vieron, o traen al menos un aviso. Y toda respuesta de Consulta y de Sostén trae un
    aviso por cada cosa que dice que quedó sin mirar. -/
theorem e2e_9_lecturas (σ : Sistema W S Q A P D) (h : σ.Cumple) (w : W) (s : S) (an : Ancla)
    (q : Q) (apoyo n : Ident) :
    ((σ.anclaje.comprobar w an).avisos = [] → ∃ c, σ.anclaje.comprobar w an = .vio c) ∧
    ((σ.consulta.evaluar s q).2.avisos = [] → ∃ b, (σ.consulta.evaluar s q).2 = .vio b) ∧
    ((σ.sosten.estado s apoyo n).2.avisos = [] → ∃ d, (σ.sosten.estado s apoyo n).2 = .vio d) ∧
    (σ.consulta.preguntar s q).2.Bien ∧
    (σ.sosten.dependeDe s apoyo n).2.Bien ∧ (σ.sosten.dependientes s apoyo n).2.Bien :=
  ⟨Vista.sin_aviso_es_visto _, Vista.sin_aviso_es_visto _, Vista.sin_aviso_es_visto _,
    h.consulta.mira_bien s q, h.sosten.dependeDe_bien s apoyo n,
    h.sosten.dependientes_bien s apoyo n⟩

/-- E2E-9, expuesto. Cualquier operación del sistema que reporta bien y que no cambia nada
    cuando no se hizo, expuesta con cualquier política del store, es una operación honesta:
    el informe ya clasificado nunca trae un "no se hizo" callado, y un error la detiene. -/
theorem e2e_9_expuesto (H : ModuloHallazgos) (hH : H.Cumple) (pol : Politica String)
    {X : Type} (f : X → X × Reporte) (hb : ∀ x, (f x).2.Bien)
    (hn : ∀ x, (f x).2.resultado ≠ .seHizo → (f x).1 = x) : (H.exponer pol f).Honesta :=
  ModuloHallazgos.exponer_honesta H hH pol f hb hn

end Sistema

end SldbSpec
