"""A registered model ``load_runtime_documents`` could not resolve, as ``on_invalid="skip"`` names it."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class UnresolvedModel:
    """A registered model that does not resolve, so none of its documents load: its
    registered name, its ``model_ref``, the store name and path it belongs to, and the
    original exception the last resolution attempt raised."""

    model: str
    model_ref: str
    store: str
    store_path: str
    error: BaseException
