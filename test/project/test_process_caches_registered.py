"""Every module-level process cache declares itself in the registry.

A global empty dict/set (or an `lru_cache`/`cache` on a module function) that
is not wrapped in `register_process_cache` -- and is not named below as
in-process state rather than a cache -- fails here, so a new cache cannot
grow a long-lived process without `sldb.api.forget_process_caches` reaching it.
"""

from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC_DIRS = [ROOT / "src", ROOT / "components", ROOT / "bases"]
# Module globals that are state, not a recomputable cache: locks held, guards
# for a build in progress here, an open transaction, callbacks, and the registry
# itself. Emptying them from outside would corrupt the work they guard.
STATE_NOT_CACHE = {
    ("components/sldb/ports/process_caches.py", "_REGISTRY"),
    ("components/sldb/store/edge_index/compose_lock.py", "_LOCKS"),
    ("components/sldb/store/edge_index/composed_disk.py", "_HELD"),
    ("components/sldb/store/io/lock.py", "_HELD"),
    ("components/sldb/store/runtime_cache_disk.py", "_DIRTY"),
    ("components/sldb/store/runtime_cache_signature.py", "_FORCE_SWEEP"),
    ("components/sldb/stores/documents/transaction_state.py", "_OPEN"),
    ("components/sldb/stores/index_build.py", "_BUILDING"),
    ("components/sldb/stores/stale_refresh.py", "_SESSION_CHECKED"),
    ("components/sldb/stores/store_location.py", "_BUILDING_LOCATIONS"),
    ("bases/sldb/mcp/signals/catalog.py", "PENDING_TOOLS"),
}
EMPTY_CALLS = {"dict", "set", "OrderedDict", "BoundedCache"}


def _is_empty_container(value: ast.expr) -> bool:
    if isinstance(value, ast.Dict):
        return not value.keys
    if isinstance(value, ast.Call) and isinstance(value.func, ast.Name):
        return value.func.id in EMPTY_CALLS and not value.args and not value.keywords
    return False


def _wrapped(value: ast.expr) -> bool:
    return isinstance(value, ast.Call) and getattr(value.func, "id", None) == "register_process_cache"


def _is_cache_decorator(deco: ast.expr) -> bool:
    text = ast.unparse(deco)
    return "lru_cache" in text or text == "cache"


def _scan() -> tuple[set[tuple[str, str]], set[tuple[str, str]]]:
    caches, allowed = set(), set(STATE_NOT_CACHE)
    for src in SRC_DIRS:
        for path in sorted(src.rglob("*.py")):
            rel = path.relative_to(ROOT).as_posix()
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=rel)
            for node in tree.body:
                if isinstance(node, (ast.Assign, ast.AnnAssign)):
                    value = node.value
                    targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                    name = getattr(targets[0], "id", None) if targets else None
                    bare = _is_empty_container(value)
                    inner = _wrapped(value) and len(value.args) > 1 and _is_empty_container(value.args[1])
                    if name and value and (bare or inner) and not _wrapped(value):
                        ((allowed if (rel, name) in STATE_NOT_CACHE else caches).add((rel, name)))
                if isinstance(node, ast.FunctionDef) and any(_is_cache_decorator(d) for d in node.decorator_list):
                    registered = f'register_process_cache("{node.name}"' in path.read_text(encoding="utf-8") or f", {node.name})" in path.read_text(encoding="utf-8")
                    if not registered and (rel, node.name) not in STATE_NOT_CACHE:
                        caches.add((rel, node.name))
    return caches, allowed


def test_no_unregistered_module_level_process_cache():
    caches, _ = _scan()
    assert caches == set(), f"register them with register_process_cache: {sorted(caches)}"


def test_state_allowlist_still_names_real_globals():
    _, allowed = _scan()
    assert allowed == STATE_NOT_CACHE
