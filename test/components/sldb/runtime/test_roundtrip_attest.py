"""A text this process proved to round-trip is not checked again when tracked; any other text is."""

from __future__ import annotations

import pytest

from sldb.core.exceptions import SLDBValidationError
from sldb.models.knowledge_surface import PythonSymbolDoc
from sldb.runtime.roundtrip_attest import attest, proven
from sldb.stores.documents import track_checks


def test_a_proven_text_skips_the_roundtrip_and_another_does_not(monkeypatch):
    calls: list[str] = []

    def counted(model_type, text):
        calls.append(text)
        return False, {}

    monkeypatch.setattr(track_checks, "validate_model_input_roundtrip", counted)
    attest(PythonSymbolDoc, "proven text")
    assert proven(PythonSymbolDoc, "proven text") and not proven(PythonSymbolDoc, "other text")
    track_checks._check_roundtrip(PythonSymbolDoc, "proven text")
    with pytest.raises(SLDBValidationError):
        track_checks._check_roundtrip(PythonSymbolDoc, "other text")
    assert calls == ["other text"]
