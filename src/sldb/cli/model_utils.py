"""Bridge for the consumers only: `registered_model` and `resolve_model_ref` live in `sldb.api`.

deskops and graph_ui still import them from here. It leaves when they import them from `sldb.api`
(contracts/identity.toml, surface_debt `interfaz-como-libreria`). Nothing in sldb imports it.
"""

from sldb.api.model_registry.load_registered_model import registered_model  # noqa: F401 - for deskops
from sldb.api.model_registry.model_reference import resolve_model_ref  # noqa: F401 - for deskops and graph_ui
