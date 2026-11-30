from __future__ import annotations
import argparse
from .legacy import add_raw_query_commands, add_raw_link_commands

def add_hidden_compat_commands(s: argparse._SubParsersAction) -> None:
    add_raw_query_commands(s, hidden=True)
    add_raw_link_commands(s, hidden=True)
