"""Packages over sldb: what a consumer package declares (models, predicates, notations,
seed documents) and how `install_package` installs it into a store.

The public names live in `sldb.api` (`install_package`, `PackageDeclaration`,
`PackageInstallReport`); discovery by `sldb.plugins` entry points is in
`sldb.stores.packages.discovery` (`docs/architecture/packages.md`).
"""
