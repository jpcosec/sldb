"""Modelos de spec del tipo `state`: statecharts con la semantica de SCXML.

Terminos de SCXML 1.0 (W3C Recommendation 2015-09-01,
https://www.w3.org/TR/2015/REC-scxml-20150901/), namespace
`http://www.w3.org/2005/07/scxml#`: `state`, `parallel`, `initial`, `final`,
`history`, `onentry`/`onexit` y, en la transicion, `event`, `cond`, `target` (el
`to` de la arista) y `type`. Se toma la semantica, no el XML ejecutable: quedan
fuera `<script>`, `<invoke>` y `<send>`, igual que en kimun (`vocab/scxml`).
`trigger_type` y `decider` no son de SCXML: son extensiones de sldb pedidas por
consumidores. `on` y `guard` siguen aceptandose como alias de entrada.
"""

from sldb.models.notation.diagram_specs.state.state_model import StateModel
from sldb.models.notation.diagram_specs.state.transition_model import TransitionModel
from sldb.models.notation.diagram_specs.state.state_data import StateData
from sldb.models.notation.diagram_specs.state.state_diagram import StateDiagram

__all__ = ["StateModel", "TransitionModel", "StateData", "StateDiagram"]
