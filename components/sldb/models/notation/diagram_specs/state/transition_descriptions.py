"""Las descripciones de los campos, tal como las declara el modelo."""

from __future__ import annotations

EVENT_DESCRIPTION = (
        "SCXML section 3.5 attribute `event` of <transition>: the event descriptor(s) that enable "
        "the transition (a space-separated list in the standard). `on` is accepted as a legacy sldb "
        "alias on input. Absent is an eventless transition: it fires whenever `cond` holds, with no "
        "event matched."
)


TYPE_DESCRIPTION = (
        "SCXML transition `type`: `external` (default; exiting and re-entering the source if the "
        "target is inside it changes active configuration) or `internal` (the source state is not "
        "exited nor re-entered; only valid from a composite state to one of its descendants)."
)


COND_DESCRIPTION = (
        "SCXML section 3.5 attribute `cond` of <transition>: the boolean guard expression that must "
        "hold for the transition to be taken (in the machine's datamodel in the standard; here an "
        "opaque label). `guard` is accepted as a legacy sldb alias on input and in attributes."
)


TRIGGER_TYPE_DESCRIPTION = (
        "sldb extension requested by consumers, not a term of the SCXML standard. Optional declared "
        "kind of trigger, e.g. `message`, `data_event`, `timer` or `api`: what kind of thing raises "
        "`event` (or satisfies `cond`, for an eventless transition). Free vocabulary, declared as an "
        "attribute instead of being glued onto `event`."
)


DECIDER_DESCRIPTION = (
        "sldb extension requested by consumers, not a term of the SCXML standard. Optional declared "
        "decider of the transition, e.g. `llm`, `classifier`, `rule` or `person`: who or what "
        "evaluates `cond` and takes the transition. Free vocabulary."
)


EXTENSIONS_DESCRIPTION = (
        "Project annotations: every transition key that starts with `x-`, kept as written "
        "(renderers ignore them). Any other unknown key in a transition is an error."
)
