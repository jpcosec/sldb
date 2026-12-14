"""The merge driver merges `store.yaml` three-way against the base (`%O`): an entry one
side removed does not come back just because the other side still has it, while entries
either side added do appear. Without a readable base it falls back to the two-way union."""
from __future__ import annotations

import pytest
import yaml

from sldb.api.stores.merge_driver import merge_driver
from sldb.api.stores.store_file_merge import merge_declaration_data
from sldb.api.stores.include_merge import merge_includes

BASE = {
    "version": 1,
    "links": [{"name": "gone-link", "path": "../gone/.sldb"}, {"name": "kept-link", "path": "../kept/.sldb"}],
    "models": [{"name": "Note", "model_ref": "m:Note"}, {"name": "Dropped", "model_ref": "m:Dropped"}],
    "predicates": {"kept_pred": {"x": 1}, "dropped_pred": {"x": 2}},
    "include": [
        {"model": "Note", "paths": ["n0.md", "removed-by-ours.md", "removed-by-theirs.md", {"path": "named.md", "name": "named"}]},
        {"model": "Atom", "glob": "atoms/*.md"},
        {"model": "Old", "glob": "old/*.md"},
    ],
}


def _variant(include_paths, *, drop_model=None, drop_link=None, drop_pred=None, add_model=None, extra_rules=()):
    include = [{"model": "Note", "paths": include_paths}, {"model": "Atom", "glob": "atoms/*.md"}]
    include += list(extra_rules)
    data = {
        **BASE,
        "links": [link for link in BASE["links"] if link["name"] != drop_link],
        "models": [m for m in BASE["models"] if m["name"] != drop_model] + ([add_model] if add_model else []),
        "predicates": {k: v for k, v in BASE["predicates"].items() if k != drop_pred},
        "include": include,
    }
    return data


def test_entry_removed_by_one_side_does_not_come_back_and_additions_from_both_appear(tmp_path):
    ours = _variant(
        ["n0.md", "removed-by-theirs.md", {"path": "named.md", "name": "named"}, "ours-new.md"],
        drop_model="Dropped", drop_link="gone-link", drop_pred="dropped_pred",
        add_model={"name": "OursModel", "model_ref": "m:Ours"},
    )
    theirs = _variant(
        ["n0.md", "removed-by-ours.md", {"path": "named.md", "name": "named"}, "theirs-new.md"],
        extra_rules=[{"model": "Theirs", "glob": "theirs/*.md"}],
    )
    files = {}
    for name, data in (("O", BASE), ("A", ours), ("B", theirs)):
        files[name] = tmp_path / name
        files[name].write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")

    assert merge_driver(str(files["O"]), str(files["A"]), str(files["B"]), ".sldb/store.yaml") == 0
    merged = yaml.safe_load(files["A"].read_text(encoding="utf-8"))

    note_paths = [_path_of(p) for p in merged["include"][0]["paths"]]
    assert "removed-by-ours.md" not in note_paths
    assert "removed-by-theirs.md" not in note_paths
    assert "ours-new.md" in note_paths and "theirs-new.md" in note_paths
    assert "n0.md" in note_paths and "named.md" in note_paths
    # A glob rule present in the base but in neither side's variant is gone; theirs' new rule appears.
    assert {"model": "Theirs", "glob": "theirs/*.md"} in merged["include"]
    assert all(rule.get("model") != "Old" for rule in merged["include"])
    assert [m["name"] for m in merged["models"]] == ["Note", "OursModel"]
    assert [link["name"] for link in merged["links"]] == ["kept-link"]
    assert list(merged["predicates"]) == ["kept_pred"]


def test_merge_includes_with_base_drops_paths_removed_by_either_side():
    base = [{"model": "Note", "paths": ["a.md", "b.md"]}]
    ours = [{"model": "Note", "paths": ["a.md", "ours.md"]}]
    theirs = [{"model": "Note", "paths": ["a.md", "b.md", "theirs.md"]}]
    merged = merge_includes(ours, theirs, base)
    assert merged == [{"model": "Note", "paths": ["a.md", "ours.md", "theirs.md"]}]


def test_merge_declaration_data_without_base_keeps_the_two_way_union():
    ours = _variant(["n0.md"], drop_model="Dropped")
    theirs = _variant(["n0.md", "removed-by-ours.md"])
    merged = merge_declaration_data(ours, theirs)
    # No base: theirs' still-present entries join ours, as before.
    paths = [_path_of(p) for rule in merged["include"] if "paths" in rule for p in rule["paths"]]
    assert "removed-by-ours.md" in paths
    assert "Dropped" in [m["name"] for m in merged["models"]]


def test_merge_driver_without_a_readable_base_falls_back_to_the_union(tmp_path):
    ours = _variant(["n0.md"])
    theirs = _variant(["n0.md", "theirs-new.md"])
    for name, data in (("A", ours), ("B", theirs)):
        (tmp_path / name).write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    assert merge_driver(str(tmp_path / "missing-base"), str(tmp_path / "A"), str(tmp_path / "B"), ".sldb/store.yaml") == 0
    merged = yaml.safe_load((tmp_path / "A").read_text(encoding="utf-8"))
    paths = [_path_of(p) for rule in merged["include"] if "paths" in rule for p in rule["paths"]]
    assert "theirs-new.md" in paths


def _path_of(item):
    return item.get("path") if isinstance(item, dict) else item
