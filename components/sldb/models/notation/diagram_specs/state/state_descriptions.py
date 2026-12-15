"""Las descripciones de los campos, tal como las declara el modelo."""

from __future__ import annotations

INITIAL_DESCRIPTION = (
        "Optional initial child state of this composite (SCXML `initial` attribute): the child in "
        "`contains` entered when the composite is entered without a specific target. SCXML has no "
        "single initial on a `parallel` state (all its regions are entered), and the diagram-level "
        "`data.initial` remains the initial of the top-level region."
)


PARALLEL_DESCRIPTION = (
        "SCXML `parallel`: this composite's `contains` are orthogonal regions that are all active at "
        "once (each region is a child state, usually composite with its own `initial`), instead of "
        "the alternative children of an ordinary composite state. A parallel state has no `initial`."
)


FINAL_DESCRIPTION = (
        "SCXML `final`: this is a final state (can only be a leaf; its result goes in `donedata` "
        "instead of being glued onto the label). A state with no outgoing transition and no "
        "`final` flag keeps validating as a final state as before."
)


DONEDATA_DESCRIPTION = (
        "Optional result carried when this `final` state is reached (SCXML `donedata`): a string "
        "for the plain result or a mapping of named values (SCXML `<param>`s), e.g. "
        "`{outcome: ready}`. Only meaningful together with `final: true`."
)


HISTORY_DESCRIPTION = (
        "SCXML `history` state: `shallow` (re-enter the last direct child) or `deep` (re-enter the "
        "last active descendant configuration). A history state is a leaf pseudostate contained by "
        "the composite whose configuration it restores; a transition may target it."
)


ONENTRY_DESCRIPTION = (
        "Optional actions executed when entering this state (SCXML `onentry` executable content), "
        "as opaque strings in order; a single string is accepted and normalized to a one-item list."
)


ONEXIT_DESCRIPTION = (
        "Optional actions executed when exiting this state (SCXML `onexit` executable content), "
        "as opaque strings in order; a single string is accepted and normalized to a one-item list."
)


EXTENSIONS_DESCRIPTION = (
        "Project annotations: every state key that starts with `x-`, kept as written (renderers "
        "ignore them). Any other unknown key in a state is an error."
)
