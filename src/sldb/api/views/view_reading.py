"""What one `run_view` evaluation reads, loaded once and shared by every section and row (H11:
the calling store's edge index, widened to the linked stores only when the view needs them)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.api.edges.edge_reading import load_edge_index, model_type_of
from sldb.api.edges.project_graph.store_project_graph import project_graph
from sldb.api.rules.rule_graph import rule_graph
from sldb.api.rules.rules_on_transition import has_rules
from sldb.api.stores.store_declaration import load_declaration
from sldb.api.views.list_views import load_view
from sldb.api.views.view_edges import tracked_ids
from sldb.api.views.view_rules import SharedRules
from sldb.core.exceptions import SLDBDocumentTargetError
from sldb.store.query_engine.wanted_documents import load_runtime_documents_for


_UNSET = object()


class ViewReading:
    """What one evaluation reads, loaded once and shared by every section and row."""

    def __init__(self, store_path: Path) -> None:
        self.store_path = store_path
        self.index = load_edge_index(store_path, include_linked=False)
        self.linked = False
        self.rows: set[str] = set()
        self.rule_ids: list[str] = []
        self._rules: SharedRules | None = None
        self._transitions: tuple | None = None
        self._project: Any = _UNSET
        self._tracked: tuple[Any, dict[str, str]] | None = None
        self._payloads: dict[str, dict[str, Any]] = {}

    def widen(self) -> None:
        """Read the linked stores too, from here on (H11: a view that names none never does)."""
        if not self.linked:
            self.index, self.linked = load_edge_index(self.store_path, include_linked=True), True
            self._payloads = {}

    def view(self, name: str) -> tuple[Any, Any]:
        """The ViewDoc `name` and its node: the calling store's own, else (H9) a linked one's,
        which widens the index to the linked stores."""
        try:
            return load_view(name, self.index, self.store_path)
        except SLDBDocumentTargetError:
            if self.linked:
                raise
            self.widen()
            return load_view(name, self.index, self.store_path)

    def rules(self) -> SharedRules:
        if self._rules is None:
            self._rules = SharedRules(rule_graph(self.store_path))
        return self._rules

    def transition_rules(self) -> tuple | None:
        """`(rules, on_transition rules)`, or None in a store without RuleDoc (then no rule
        runs, as in `edges_holding`)."""
        if self._transitions is None and has_rules(self.store_path):
            self._transitions = (self.rules(), [r for r in self.rules().rules() if r.get("moment") == "on_transition"])
        return self._transitions

    def tracked(self) -> dict[str, str]:
        """`{path: export_id}` of every document the index reads, once per index (it widens)."""
        if self._tracked is None or self._tracked[0] is not self.index:
            self._tracked = (self.index, tracked_ids(self.index))
        return self._tracked[1]

    def payloads_for(self, rows: list[dict[str, str]]) -> dict[str, dict[str, Any]]:
        """The complete extracted payloads of exactly `rows` (selected documents with a field
        the index projection lacks), by export id; a row that does not load is absent, so its
        field reads as absent. Only those documents are loaded — by model and name/path, per
        store — never the whole store; cached per evaluation, so a row shown by two sections
        loads once. Reach follows the index as widened."""
        missing = [row for row in rows if row["export_id"] not in self._payloads]
        if missing:
            wanted = [(_store_name_of(row), row["model"], row["name"], row["path"]) for row in missing]
            docs = load_runtime_documents_for(self.store_path, model_type_of, wanted, include_linked=self.linked)
            for doc in docs:
                self._payloads[_full_export_id(doc)] = dict(doc.payload)
            for row in missing:  # a document that did not load stays absent, and is not retried per row
                self._payloads.setdefault(row["export_id"], {})
        return {row["export_id"]: self._payloads[row["export_id"]] for row in rows}

    def project(self) -> Any:
        """The declared project graph (GD21), or None when `store.yaml` is absent or declares none."""
        if self._project is _UNSET:
            self._project = project_graph(self.store_path) if declares_project_graph(self.store_path) else None
        return self._project


def _store_name_of(row: dict[str, str]) -> str:
    """The store a selected row belongs to: `local`, or the link alias prefixing its export id."""
    local_id = f"{row['model']}:{row['name']}"
    if row["export_id"] == local_id:
        return "local"
    return row["export_id"][: -(len(local_id) + 1)] if row["export_id"].endswith(f":{local_id}") else "local"


def _full_export_id(doc: Any) -> str:
    """The export id `doc` carries in the composed index: `Model:name`, `<link>:Model:name` behind a link."""
    return f"{doc.model_name}:{doc.name}" if doc.store_name == "local" else f"{doc.store_name}:{doc.model_name}:{doc.name}"


def declares_project_graph(store_path: Path) -> bool:
    try:
        return load_declaration(store_path).project_graph is not None
    except FileNotFoundError:
        return False
