"""`apply_includes` tracks a declaration's pending files as one batch: one `on_write` pass
and one derived (edges included) rebuild for the whole call, leaving the same store as
tracking the files one by one, and scaling linearly in the number of files."""

from __future__ import annotations

import sys
import time
from pathlib import Path

import pytest

import sldb.api as api
from sldb.api import DeclaredStore
from sldb.core import finding_route
from sldb.core.exceptions import SLDBRuleViolationError
from sldb.runtime.validation import render_model_markdown
from sldb.stores.apply_includes_batch import track_includes_batch
from sldb.stores.documents.on_write_gate import deferring_errors
from test_rules_evaluation import MODULE, MODELS, World, world  # noqa: F401 - the fixture

import sldb.store.ops as store_ops
import sldb.stores.apply_includes_batch as includes_batch


def _write_pending(world: World, count: int) -> list[str]:
    model_type = api.resolve_model_ref(f"{MODULE}:X", world.py)
    names = []
    for i in range(count):
        name = f"x{3 + i}"
        payload = {"title": name, "status": "closed" if i % 2 else "open", "depends_on": "X:x1"}
        (world.root / f"{name}.md").write_text(render_model_markdown(model_type, payload) + "\n", encoding="utf-8")
        names.append(name)
    return names


def _declaration(world: World, names: list[str]):
    declaration = DeclaredStore.at(world.store).declare()
    return declaration.model_copy(update={"include": [{"model": "X", "paths": [f"{n}.md" for n in names]}]})


def _store_files(world: World) -> dict[str, bytes]:
    base = str(world.root.parent).encode()
    return {p.relative_to(world.store).as_posix(): p.read_bytes().replace(base, b"<BASE>") for p in sorted(world.store.rglob("*")) if p.is_file() and not p.name.endswith(("-wal", "-shm"))}


def _second_world(tmp_path: Path) -> World:
    base = tmp_path / "second"
    base.mkdir()
    (base / f"{MODULE}.py").write_text(MODELS, encoding="utf-8")
    sys.path.insert(0, str(base))
    try:
        return World(base)
    finally:
        sys.path.remove(str(base))


def _capture_alerts() -> tuple[list, object]:
    seen: list = []

    def capture(findings):
        seen.extend((f.level, f.code, f.subject) for f in findings)

    finding_route.listen(capture)
    return seen, capture


def test_apply_includes_leaves_the_same_store_as_tracking_one_by_one(world: World, tmp_path: Path) -> None:
    world.rule("closed", moment="on_write", severity="alert")
    names = _write_pending(world, 6)
    other = _second_world(tmp_path)
    other.rule("closed", moment="on_write", severity="alert")
    assert _write_pending(other, 6) == names
    alerts, capture = _capture_alerts()
    try:
        tracked = DeclaredStore.at(world.store).apply_includes(_declaration(world, names))
        batch_alerts = sorted(alerts)
        alerts.clear()
        for name in names:
            api.track_document_file(other.store, "X", other.root / f"{name}.md", name, other.py, force=True)
        sequential_alerts = sorted(alerts)
    finally:
        finding_route._LISTENERS.remove(capture)
    assert tracked == [f"{n}.md" for n in names]
    assert batch_alerts == sequential_alerts != []
    assert DeclaredStore.at(world.store).tracked_rows() == DeclaredStore.at(other.store).tracked_rows()
    assert _store_files(world) == _store_files(other)


def test_apply_includes_rebuilds_edges_and_checks_rules_once(world: World, monkeypatch: pytest.MonkeyPatch) -> None:
    world.rule("closed", moment="on_write", severity="alert")
    names = _write_pending(world, 6)
    edges, checks = [], []
    real_edges, real_check = store_ops.rebuild_edges_indexes, includes_batch.check_on_write_batch

    def counted_edges(*args, **kwargs):
        edges.append(1)
        return real_edges(*args, **kwargs)

    def counted_check(*args, **kwargs):
        checks.append(1)
        return real_check(*args, **kwargs)

    monkeypatch.setattr(store_ops, "rebuild_edges_indexes", counted_edges)
    monkeypatch.setattr(includes_batch, "check_on_write_batch", counted_check)
    assert DeclaredStore.at(world.store).apply_includes(_declaration(world, names)) == [f"{n}.md" for n in names]
    assert edges == [1] and checks == [1]
    assert track_includes_batch is not None


def test_apply_includes_with_a_rejected_document_registers_none(world: World) -> None:
    world.rule("not-closed", moment="on_write", condition='status = "open"')
    names = _write_pending(world, 3)  # x3 open, x4 closed (rejected), x5 open
    declaration = _declaration(world, names)
    before = DeclaredStore.at(world.store).tracked_rows()
    with pytest.raises(SLDBRuleViolationError):
        DeclaredStore.at(world.store).apply_includes(declaration)
    assert DeclaredStore.at(world.store).tracked_rows() == before
    assert all(api.edge_node(world.store, f"X:{name}") is None for name in names)


def test_apply_includes_inside_deferring_errors_registers_all_and_collects(world: World) -> None:
    world.rule("not-closed", moment="on_write", condition='status = "open"')
    names = _write_pending(world, 3)
    declaration = _declaration(world, names)
    with deferring_errors() as findings:
        tracked = DeclaredStore.at(world.store).apply_includes(declaration)
    assert tracked == [f"{n}.md" for n in names]
    tracked_names = {name for _, _, name in DeclaredStore.at(world.store).tracked_rows()}
    assert set(names) <= tracked_names
    assert [(f.level, f.code, f.subject) for f in findings] == [("error", "rules/not-closed", "X:x4")]


def test_apply_includes_scales_linearly(world: World, tmp_path: Path) -> None:
    small = _write_pending(world, 20)
    start = time.perf_counter()
    DeclaredStore.at(world.store).apply_includes(_declaration(world, small))
    small_time = time.perf_counter() - start
    other = _second_world(tmp_path)
    large = _write_pending(other, 80)
    start = time.perf_counter()
    DeclaredStore.at(other.store).apply_includes(_declaration(other, large))
    large_time = time.perf_counter() - start
    assert large_time < small_time * 10
