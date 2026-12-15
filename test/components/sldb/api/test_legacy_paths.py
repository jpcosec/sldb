"""The old `sldb.api` module paths still import, as the very module that now holds them."""

from __future__ import annotations

import importlib

import pytest

import sldb.api  # noqa: F401 - installs the legacy finder
from sldb.api.legacy_paths import MODULE_MOVES, PACKAGE_MOVES, current_name


@pytest.mark.parametrize("old", sorted(MODULE_MOVES) + sorted(PACKAGE_MOVES))
def test_an_old_path_is_the_current_module(old: str) -> None:
    assert importlib.import_module(old) is importlib.import_module(current_name(old))


def test_a_submodule_of_a_moved_package_follows_it() -> None:
    old = importlib.import_module("sldb.api.documents.frontmatter_keys")
    new = importlib.import_module("sldb.stores.documents.frontmatter_keys")
    assert old is new
    assert old.undeclared_frontmatter_keys is new.undeclared_frontmatter_keys


def test_a_name_that_never_moved_is_left_alone() -> None:
    assert current_name("sldb.api.where") is None
    assert current_name("sldb.stores") is None
