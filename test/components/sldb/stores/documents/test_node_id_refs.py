"""A document's node id `Model:name` resolves in every document operation, as `Model/name`,
the bare name and the path do (pedido de deskops2: `take_transition` aceptaba la forma y
`Transaction.update` no)."""

from __future__ import annotations

import importlib.util as _ilu
from pathlib import Path as _P

import pytest

import sldb.api as api

_spec = _ilu.spec_from_file_location("_api_test_conftest", _P(__file__).with_name("conftest.py"))
_conftest = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(_conftest)
PAYLOAD = _conftest.PAYLOAD


@pytest.mark.parametrize("ref", ["login", "TicketDoc/login", "TicketDoc:login", "login.md"])
def test_transaction_update_takes_every_form_of_the_reference(api_store, ref):
    edited = {**PAYLOAD, "title": f"vía {ref}"}
    with api.transaction(api_store.store, api_store.pythonpath) as tx:
        tx.update(ref, edited)
    assert f"vía {ref}" in (api_store.root / "login.md").read_text(encoding="utf-8")


def test_apply_batch_takes_the_node_id(api_store):
    edited = {**PAYLOAD, "title": "por nodo"}
    api.apply_batch(api_store.store, [{"id": "TicketDoc:login", "action": "update", "payload": edited}], api_store.pythonpath)
    assert "por nodo" in (api_store.root / "login.md").read_text(encoding="utf-8")


def test_a_node_id_with_an_unknown_model_is_not_found(api_store):
    with pytest.raises(api.SLDBError, match="not found"):
        with api.transaction(api_store.store, api_store.pythonpath) as tx:
            tx.update("NoSuchDoc:login", PAYLOAD)
