"""`install_package` con el sync de notaciones inyectado: la fachada está sobre `views` y sobre `stores`."""

from __future__ import annotations

from pathlib import Path

from sldb.stores.packages.install_package import install_package as _install_package
from sldb.stores.packages.package_declaration import PackageDeclaration
from sldb.stores.packages.package_install_report import PackageInstallReport
from sldb.views.notations.notation_sync import sync_notation


def install_package(store: str | Path, declaration: PackageDeclaration, *, apply: bool = True) -> PackageInstallReport:
    """Install `declaration` in the store, then synchronize its declared notations."""
    return _install_package(store, declaration, apply=apply, sync_notation_fn=sync_notation)
