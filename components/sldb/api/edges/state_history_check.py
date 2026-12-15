"""The state machine over git history: every state a commit range moved was a transition taken.

`take_transition` is the only write that moves a state, but a file can be edited by hand and
committed. For each document of a model with `__state_machine__` that the range `since..until`
changed, the check reads the payload at both ends (`git show`) and asks:

- the history only grew: the old entries are the first ones of the new history;
- each appended entry (`<relation>` or `<relation>: <note>`) is an authored edge leaving the
  state the document was in, and taking them in order leads to the state it is in now (a
  `terminal` edge leads to `final`);
- without a history field, the old and new states are joined by one authored edge.

A document new in the range starts from `initial` (or empty). The edges are the store's graph
as it is now. Each break is an error finding `states/untaken-change` on the document.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.api.documents.extract_payload import extract_payload
from sldb.api.edges.state_machine import StateMachine, machine_of
from sldb.api.edges.transition_edges import targets
from sldb.api.stores.open_store import open_store
from sldb.core.finding import Finding
from sldb.ports.git import git_output, git_stdout, toplevel
from sldb.store.layout import project_root

CODE = "states/untaken-change"


def state_history_check(store: str | Path | None, since: str, until: str = "HEAD", pythonpath: str | None = None) -> list[Finding]:
    """The documents whose state moved in `since..until` without a transition, as error findings."""
    store_path = open_store(store, mode="readonly").store_path
    root = project_root(store_path).resolve()
    top = toplevel(root) or root
    changed = set(git_stdout(top, "diff", "--name-only", f"{since}..{until}").split())
    found: list[Finding] = []
    for name, model_type, machine in _machines(store_path, pythonpath):
        for node, rel in _changed_documents(store_path, root, top, name, changed):
            ends = [_payload_at(top, rev, rel, model_type) for rev in (since, until)]
            found += [] if ends[1] is None else _check(store_path, machine, node, *ends)
    return found


def _machines(store_path: Path, pythonpath: str | None) -> list[tuple[str, type, StateMachine]]:
    """`(model, class, machine)` of each model of the store that declares `__state_machine__`."""
    from sldb.schema.model_registry.load_registered_model import load_registered_model

    found = []
    for name in _models(store_path):
        model_type = load_registered_model(store_path, name, pythonpath).model_type
        machine = machine_of(model_type)
        found += [] if machine is None else [(name, model_type, machine)]
    return found


def _changed_documents(store_path: Path, root: Path, top: Path, model: str, changed: set[str]) -> list[tuple[str, str]]:
    """`(Model:name, path from the git top)` of the model's own documents the range changed."""
    from sldb.api.stores.resolve_indexed_document import indexed_payloads

    rows = [(row, (root / row["path"]).resolve().relative_to(top).as_posix()) for row in indexed_payloads(store_path, model) if row["model"] == model]
    return [(f"{model}:{row['name']}", rel) for row, rel in rows if rel in changed]


def _models(store_path: Path) -> list[str]:
    from sldb.store.io import load_store_index

    return [m.name for m in load_store_index(store_path, copy=False).models]


def _payload_at(top: Path, rev: str, rel: str, model_type: type) -> dict[str, Any] | None:
    text = git_output(top, "show", f"{rev}:{rel}")
    return None if text is None else extract_payload(model_type, text)


def _check(store_path: Path, machine: StateMachine, node: str, before: dict[str, Any] | None, after: dict[str, Any]) -> list[Finding]:
    state = str((before or {}).get(machine.state) or machine.initial or "")
    end = str(after.get(machine.state) or machine.initial or "")
    if not machine.history:
        joined = state == end or end in targets(store_path, machine, state, None)
        return [] if joined else [_finding(node, f"no authored transition leads from {state!r} to {end!r}")]
    old, new = list((before or {}).get(machine.history) or []), list(after.get(machine.history) or [])
    if new[: len(old)] != old:
        return [_finding(node, f"{machine.history!r} was rewritten, not appended to ({old} -> {new})")]
    return _walk(store_path, machine, node, state, end, new[len(old):])


def _walk(store_path: Path, machine: StateMachine, node: str, state: str, end: str, entries: list[Any]) -> list[Finding]:
    """Take the appended history entries in order from `state`; they must lead to `end`."""
    for relation in (str(entry).split(":", 1)[0].strip() for entry in entries):
        moved = _step(store_path, machine, state, relation)
        if moved is None:
            return [_finding(node, f"no {relation} transition leaves {state!r} (the state moved to {end!r} without taking one)")]
        state = moved
    return [] if state == end else [_finding(node, f"{machine.state!r} is {end!r}, but the transitions in {machine.history!r} lead to {state!r}")]


def _step(store_path: Path, machine: StateMachine, state: str, relation: str) -> str | None:
    """The state the authored edge `relation` out of `state` leads to; None when there is none."""
    found = targets(store_path, machine, state, relation)
    return found[0] if found else None


def _finding(node: str, what: str) -> Finding:
    return Finding("error", CODE, node, what, "move the state with `sldb edges take` (take_transition), never by editing the file")
