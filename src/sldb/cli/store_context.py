"""Bridge for the consumers only: `get_store_context` lives in `sldb.api` (`sldb.api.stores.store_context`).

deskops and graph_ui still import it from here. It leaves when they import it from `sldb.api`
(contracts/identity.toml, surface_debt `interfaz-como-libreria`). Nothing in sldb imports it.
"""

from sldb.api.stores.store_context import get_store_context  # noqa: F401 - for deskops and graph_ui
