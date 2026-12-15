"""The directory an owner's model imports from, read off the path the owner registers.

An owner with a `src/` layout registers `src/pron/models/anchor.py` for `pron.models:AnchorDoc`:
the package starts at `src/`, not at the project root, so putting only the root on `sys.path`
leaves the inherited model unimportable. The root is the path up to the module's top package.
"""

from __future__ import annotations

from pathlib import Path


def import_root(owner_root: Path, model_ref: str, registered_path: str) -> Path:
    """`owner_root` joined with what precedes the module of `model_ref` in `registered_path`;
    `owner_root` itself when the path is empty, absolute or does not contain that module. A
    top-level module file (`wiki-spec/_construccion/modelos.py` for `modelos:Termino`) imports
    from its own folder, which the top-package rule alone missed."""
    if not registered_path or Path(registered_path).is_absolute():
        return owner_root
    parts = Path(registered_path).parts
    module = tuple(model_ref.split(":", 1)[0].split("."))
    named = parts[:-1] + (parts[-1][:-3],) if parts[-1].endswith(".py") and parts[-1] != "__init__.py" else parts
    if module[0] in parts[:-1]:
        return owner_root.joinpath(*parts[: parts.index(module[0])])
    if named[-len(module):] == module:
        return owner_root.joinpath(*named[:-len(module)])
    return owner_root
