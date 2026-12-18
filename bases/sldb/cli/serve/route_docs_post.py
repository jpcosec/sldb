"""The POST routes `routes.dispatch_post` serves that no module's own table documents.

`(method, path)` -> one line. `hydra_doc` reads this with every other route table.
"""

from __future__ import annotations

POST_ROUTE_DOCS = {
    ("POST", "/save"): "Save a batch of changes with optimistic control (`expected`).",
    ("POST", "/docs"): "Create and track one document.",
    ("POST", "/docs/create"): "Create a document and track it.",
    ("POST", "/docs/track"): "Track an existing file as a document.",
    ("POST", "/docs/untrack"): "Stop tracking a document.",
    ("POST", "/extract/segments"): "Extract the segments of a markdown text for a model.",
    ("POST", "/edges/rewrite"): "Rewrite the references to a document.",
    ("POST", "/models/create"): "Create a model draft.",
    ("POST", "/models/fields-add"): "Add a field to a model draft.",
    ("POST", "/models/fields-remove"): "Remove a field from a model draft.",
    ("POST", "/models/metadata-edit"): "Edit the metadata of a model draft.",
    ("POST", "/models/template-edit"): "Edit the template of a model draft.",
    ("POST", "/models/validate"): "Validate a model draft.",
    ("POST", "/models/promote"): "Promote a model draft.",
    ("POST", "/notations/resolve"): "Resolve the documents a notation draws.",
    ("POST", "/views/projection/evaluate"): "Evaluate a projection view given in the body.",
    ("POST", "/views/projection/save"): "Save a projection view.",
    ("POST", "/annotations"): "Create an annotation `{target, body, creator, ...}` on a document; the target must exist.",
    ("POST", "/anchors"): "Write an anchor.",
    ("POST", "/anchors/resolve-selection"): "The anchor a text selection resolves to, from the body.",
}
