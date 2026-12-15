"""A renderable component spec built from an evaluated projection view, selection included."""

from __future__ import annotations

from typing import Any

from sldb.views.notations.component_spec_constants import GraphFilter, SpecHeader
from sldb.views.notations.component_spec_graph import component_spec_from_graph
from sldb.views.notations.projection_filters import doc_title


def projection_spec(view: dict[str, Any], selected: dict[str, Any], triples: list[tuple[str, str, str]], relations: list[str]) -> dict[str, Any]:
    """The component spec of `selected` and their edges: nodes named by title, kinded by model.

    The selection is the projection view's own (entries with their `where`), so the spec
    carries exactly what the view selected, unlike a spec compiled from the whole graph.
    """
    header = SpecHeader(
        spec_id=str(view.get("name") or view.get("id") or "projection"),
        title=str(view.get("title") or view.get("name") or "projection"),
        source="projection view",
    )
    graph_filter = GraphFilter(relations=tuple(relations)) if relations else GraphFilter(exclude_relations=())
    nodes = {node_id: "sldb_document" for node_id in selected}
    attrs = {node_id: {"label": doc_title(doc), "kind": doc.model_name} for node_id, doc in selected.items()}
    return component_spec_from_graph(nodes, triples, graph_filter=graph_filter, header=header, attrs=attrs)
