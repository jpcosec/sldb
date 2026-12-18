"""The GET routes `routes.dispatch_get` serves that no module's own table documents.

`(method, path)` -> one line. `hydra_doc` reads this with every other route table.
"""

from __future__ import annotations

GET_ROUTE_DOCS = {
    ("GET", "/api-doc"): "This document: the routes of the server as a Hydra ApiDocumentation.",
    ("GET", "/health"): "Health of the served store and its environment.",
    ("GET", "/schema"): "Models of the store with their fields, as JSON.",
    ("GET", "/graph"): "Documents of the store as graph nodes.",
    ("GET", "/semantic-export"): "The semantic export of the store.",
    ("GET", "/graph/neighborhood"): "Nodes within `?depth=` of `?id=`.",
    ("GET", "/graph/path"): "Shortest path between `?from=` and `?to=`.",
    ("GET", "/graph/cycles"): "Cycles of the graph, up to `?limit=`.",
    ("GET", "/graph/components"): "Connected components of the graph.",
    ("GET", "/graph/central"): "Most connected nodes of the graph.",
    ("GET", "/graph/isolated"): "Nodes with no edges.",
    ("GET", "/project-graph/nodes"): "Nodes of the project graph.",
    ("GET", "/project-graph/edges"): "Edges of the project graph.",
    ("GET", "/project-graph/missing"): "References of the project graph that resolve to nothing.",
    ("GET", "/document"): "One tracked document, `?id=`, with its payload and IR.",
    ("GET", "/document/ir"): "The IR of one tracked document, `?id=`.",
    ("GET", "/document/segments"): "The segments of one tracked document, `?id=`.",
    ("GET", "/docs/select"): "`sldb docs select` over HTTP, same parameters.",
    ("GET", "/models"): "The catalog of models.",
    ("GET", "/models/detail"): "The full contract of the model `?model=`.",
    ("GET", "/lint"): "The lint report of the store.",
    ("GET", "/notations"): "The notations of the store.",
    ("GET", "/notations/view"): "The notation view resolved for `?spec=`.",
    ("GET", "/views/projection"): "The projection views of the store.",
    ("GET", "/views/projection/evaluate"): "A projection view, `?view=`, evaluated.",
    ("GET", "/stores"): "The served store: path, root, counts and linked stores.",
    ("GET", "/stores/check"): "Integrity of the store and divergence of models from disk.",
    ("GET", "/corpus/rank"): "Documents ranked against `?q=`.",
    ("GET", "/similar"): "Graph neighbours of the node `?id=`.",
    ("GET", "/fields"): "The fields of the document `?doc=`.",
    ("GET", "/sections"): "The sections of the document `?doc=`.",
    ("GET", "/ast"): "The AST of the document `?doc=`.",
    ("GET", "/find"): "Search `?q=` over documents, as `sldb find`.",
    ("GET", "/extract"): "The payload of the document `?doc=`, as JSON or `?format=yaml`.",
    ("GET", "/render"): "The document `?doc=` rendered as markdown, or the sample of `?model=`.",
    ("GET", "/anchors"): "The anchors of the store.",
    ("GET", "/anchors/coverage"): "Coverage of the code by anchors.",
    ("GET", "/anchors/resolve-selection"): "The anchor a text selection resolves to, from query parameters.",
    ("GET", "/anchors/{name}"): "The anchored fragment and its state, for the anchor `name`.",
    ("GET", "/edges/referrers"): "The documents that reference `?target=`.",
}
