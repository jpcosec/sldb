"""`sldb stores init-hook-check`: what the pre-commit hook installed by `stores init` runs."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any


def init_hook_check_command(args: Any) -> int:
    """1 (and the refusal on stderr) when a staged tracked document changed without sldb; 0 otherwise."""
    from sldb.api.stores.staged_hand_edits import hand_edit_message, staged_hand_edits

    edited = staged_hand_edits(Path(args.store).resolve() if args.store else Path.cwd() / ".sldb")
    if edited:
        print(hand_edit_message(edited), file=sys.stderr)
        return 1
    return 0
