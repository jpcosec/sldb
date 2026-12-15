"""D3: resources fetched deep inside functions; module level and TYPE_CHECKING do not count."""
import os
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sldb.store import Store

HOME = os.environ.get("HOME")


def deep(path):
    store = open_store(path)
    cwd = Path.cwd()
    debug = os.environ.get("DEBUG")
    from json import dumps
    return store, cwd, debug, dumps


def injected(store: "Store", cwd: Path):
    return store, cwd


def open_store(path):
    return path
