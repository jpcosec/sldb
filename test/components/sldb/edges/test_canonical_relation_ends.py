"""`edges canonicalize` (AD08): the RelationDoc ends written in an old spelling become canonical.

Without `--apply` it only reports; with it the store ends up canonical, the edges it reads are
the same, and a second run changes nothing.
"""

from __future__ import annotations

import json

from sldb.cli import main as cli_main
from test_edges_to_any_address import World, world  # noqa: F401

import sldb.api as api

OLD = {
    "by-export-id": ("Spec:a", "Spec:b"),
    "by-url": ("sldb://document/Spec:a", "st/Spec/b"),
    "by-docs-path": ("docs/Spec/a", "st/Spec/b#scope"),
    "by-dotted": ("st.{Spec}.a.owner", "file:notes/b.txt"),
}


def _edges(world: World) -> list[tuple]:
    api.rebuild_edges(world.store, world.py)
    found = api.edges_from(world.store, "Spec:a", "same_owner")
    return sorted((e.source, e.target, e.metadata.get("source_path") or "", e.metadata.get("target_path") or "") for e in found)


def _ends(world: World) -> dict[str, tuple[str, str]]:
    from sldb.stores.documents.document_payload import runtime_document

    return {name: (doc.payload["source_id"], doc.payload["target_id"]) for name in OLD
            for doc in [runtime_document(world.store, world.py, f"RelationDoc/{name}")]}


def _seeded(world: World) -> World:
    (world.root / "notes").mkdir()
    (world.root / "notes" / "b.txt").write_text("b\n", encoding="utf-8")
    for name, (source, target) in OLD.items():
        world.relation(name, source, target)
    return world


def test_without_apply_it_reports_and_writes_nothing(world):
    _seeded(world)
    report = api.canonicalize_relation_ends(world.store, pythonpath=world.py)
    assert not report.applied
    assert {(c.document, c.field, c.after) for c in report.changed} == {
        ("RelationDoc:by-export-id", "source_id", "st/Spec/a"), ("RelationDoc:by-export-id", "target_id", "st/Spec/b"),
        ("RelationDoc:by-url", "source_id", "st/Spec/a"), ("RelationDoc:by-docs-path", "source_id", "st/Spec/a"),
        ("RelationDoc:by-dotted", "source_id", "st/Spec/a/owner"),
    }
    assert _ends(world)["by-url"] == OLD["by-url"]


def test_apply_leaves_the_store_canonical_keeps_the_edges_read_and_repairs_the_broken_ones(world):
    """Only `Model:name` was read as an end before AD08: the other old spellings were edges
    `edges check` already reported as broken. After the rewrite every edge is read, the one that
    was read is unchanged, and a second run is a no-op."""
    _seeded(world)
    before = _edges(world)
    assert before == [("st/Spec/a", "st/Spec/b", "", "")] and not api.check_edges(world.store).ok
    assert api.canonicalize_relation_ends(world.store, apply=True, pythonpath=world.py).applied
    assert _ends(world) == {"by-export-id": ("st/Spec/a", "st/Spec/b"), "by-url": ("st/Spec/a", "st/Spec/b"),
                            "by-docs-path": ("st/Spec/a", "st/Spec/b#scope"), "by-dotted": ("st/Spec/a/owner", "file:notes/b.txt")}
    after = _edges(world)
    assert set(before) <= set(after) and api.check_edges(world.store).ok
    assert after == sorted([("st/Spec/a", "st/Spec/b", "", ""), ("st/Spec/a", "st/Spec/b", "", ""),
                            ("st/Spec/a", "st/Spec/b", "", "#scope"), ("st/Spec/a", "file:notes/b.txt", "owner", "")])
    again = api.canonicalize_relation_ends(world.store, apply=True, pythonpath=world.py)
    assert not again.applied and again.changed == []


def test_the_cli_reports_as_json_and_applies_with_the_flag(world, capsys):
    _seeded(world)
    args = ["edges", "canonicalize", "--store", str(world.store), "--pythonpath", world.py, "--format", "json"]
    assert cli_main(args) == 0
    assert len(json.loads(capsys.readouterr().out)["changed"]) == 5
    assert cli_main([*args, "--apply"]) == 0
    assert json.loads(capsys.readouterr().out)["applied"] is True
    assert cli_main(args) == 0 and json.loads(capsys.readouterr().out)["changed"] == []


def test_a_linked_export_id_gets_its_store_prefix():
    from sldb.edges.canonical_ends import canonical_end

    assert canonical_end("otro:Spec:a") == "otro:st/Spec/a"
    assert canonical_end("file:x.md") == "file:x.md"
    assert canonical_end("st/Spec/a") == "st/Spec/a"
