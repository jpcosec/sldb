"""Where an absolute path written on another machine sits here (`scan_absolute_refs`): under this
project or a linked store when it exists, else placed by the ecosystem folder that holds this
project; a path that cannot be placed comes with the reason."""

from __future__ import annotations

from pathlib import Path
from sldb.api.stores.ecosystem_placing import resolve_foreign
from sldb.api.stores.placed_path import format_placed, path_under


def path_candidates(store_path: Path, root: Path) -> list[tuple[Path, str | None]]:
    """`(root, link name or None)` for this project and each linked store, resolved here.

    The linked roots come from `store_links`, which reads each link through
    `link_path.resolve_link`: the recorded path when a store is there, else the store this
    machine's catalog knows under the link's name.
    """
    from sldb.api.stores.store_links import store_links

    candidates = [(root, None)]
    for link in store_links(store_path):
        linked = Path(link["resolved"]).resolve()
        linked_root = linked.parent if linked.name == ".sldb" else linked
        if linked_root != root:
            candidates.append((linked_root, link["name"]))
    return candidates


def resolve_absolute(root: Path, candidates: list[tuple[Path, str | None]], value: str) -> tuple[str | None, str]:
    """The value to write for the absolute `value`, or why it cannot be rewritten."""
    path = Path(value.strip())
    if path.exists():
        resolved = path.resolve()
        hits = [(base, path_under(resolved, base)) for base, _ in candidates]
        hits = [(base, rest) for base, rest in hits if rest is not None]
        if not hits:
            return None, "the path exists here but is under neither this project nor a linked store"
        base, rest = max(hits, key=lambda hit: len(hit[0].parts))
        return format_placed(root, candidates, base, rest)
    return resolve_foreign(root, candidates, path)


