"""Reusa las fixtures dlos bricks `api` y `documents`: un store con un modelo y un documento."""

from __future__ import annotations

import importlib.util
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location(
    "sldb_api_test_conftest", Path(__file__).parents[2] / "api" / "conftest.py"
)
_MODULE = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_MODULE)

ApiStore = _MODULE.ApiStore
api_store = _MODULE.api_store
MODULE = _MODULE.MODULE
MODELS_SOURCE = _MODULE.MODELS_SOURCE
PAYLOAD = _MODULE.PAYLOAD
