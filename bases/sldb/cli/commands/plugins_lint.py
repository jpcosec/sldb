"""`sldb plugins lint <módulo>`: linteo por AST de la interfaz de un plugin.

Sale con código 1 nombrando cada falla (sin docstring, nombre o parámetro
genérico de sldb); 0 si la interfaz está limpia. El módulo no se importa.
"""

from __future__ import annotations

import json
import sys
from typing import Any

from sldb.api import lint_plugin_interface


def plugins_lint_command(args: Any) -> int:
    """Lintea `args.module` y reporta cada problema; 1 si hay, 0 si no."""
    try:
        problems = lint_plugin_interface(args.module)
    except FileNotFoundError as exc:
        print(f"plugins lint: {exc}", file=sys.stderr)
        return 1
    _report(problems, args)
    return 1 if problems else 0


def _report(problems: list[str], args: Any) -> None:
    if getattr(args, "format", "text") == "json":
        print(json.dumps({"module": args.module, "problems": problems}, indent=2))
    elif problems:
        print("plugins lint:")
        for problem in problems:
            print(f"  - {problem}")
    else:
        print(f"plugins lint: {args.module}: interfaz limpia")
