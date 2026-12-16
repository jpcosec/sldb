"""Reading a node id: its kind and its bare form, for the canonical addresses `node_ids` writes
and for the old `sldb://<kind>/...` ids, which are still accepted as input."""

from __future__ import annotations

_OLD = "sldb://"
_REFERENCE_KINDS = {"file:": "file", "anchor:": "anchor", "unresolved:": None}


def kind(node_id: str) -> str | None:
    """The kind a node id names: document, section, model, field, semantic_tag, relation_type,
    store, file, anchor (or an unresolved placeholder's); None when it is not a node id."""
    if node_id.startswith(_OLD):
        rest = node_id[len(_OLD):]
        return rest.split("/", 1)[0] if "/" in rest else None
    for prefix, name in _REFERENCE_KINDS.items():
        if node_id.startswith(prefix):
            return name or _unresolved_kind(node_id)
    return _structural_kind(node_id)


def _unresolved_kind(node_id: str) -> str:
    return "unresolved_" + node_id[len("unresolved:"):].split("/", 1)[0]


def _structural_kind(node_id: str) -> str | None:
    if node_id == "se" or node_id.startswith("se/") or _local(node_id).startswith("se/"):
        return "semantic_tag"
    path = _structural_path(node_id)
    if path is None:
        return None
    return _kind_of_path(path)


def _kind_of_path(path: str) -> str:
    if not path:
        return "store"
    if "#" in path:
        return "section"
    segments = path.split("/")
    if len(segments) == 1:
        return "model"
    if segments[1].startswith("@"):
        return "field"
    return "relation_type" if segments[0] == "RelationTypeDoc" else "document"


def _local(node_id: str) -> str:
    """The id without a `store:` prefix (a prefix holds no `/`)."""
    head, sep, rest = node_id.partition(":")
    spaced = rest in ("st", "se") or rest.startswith(("st/", "se/"))
    return rest if sep and head and "/" not in head and spaced else node_id


def _structural_path(node_id: str) -> str | None:
    local = _local(node_id)
    return "" if local == "st" else (local[3:] if local.startswith("st/") else None)


def bare(node_id: str) -> str:
    """The id in its short form: `Model:name` (`store:Model:name` if linked) for a document,
    `Model:name#path` for a section, the model, `Model.field`, the tag, the relation type's
    name, the anchor's symbol, `file:<path>`; one that is no node id passes through."""
    if node_id.startswith(_OLD):
        return _old_bare(node_id)
    if node_id.startswith("file:"):
        return node_id
    if node_id.startswith("anchor:"):
        return node_id[len("anchor:"):]
    return _structural_bare(node_id, kind(node_id))


def _old_bare(node_id: str) -> str:
    rest = node_id[len(_OLD):]
    if rest.startswith("file/"):
        return "file:" + rest[len("file/"):]
    return rest.split("/", 1)[1] if "/" in rest else rest


def _structural_bare(node_id: str, found: str | None) -> str:
    if found is None:
        return node_id
    if found == "semantic_tag":
        return _local(node_id)[3:]
    path, store = _structural_path(node_id) or "", _store(node_id)
    return _bare_of(found, path, store) if found != "store" else "store"


def _store(node_id: str) -> str:
    local = _local(node_id)
    return node_id[: len(node_id) - len(local)] if local != node_id else ""


def _bare_of(found: str, path: str, store: str) -> str:
    doc, _, section = path.partition("#")
    segments = doc.split("/")
    if found == "model":
        return segments[0]
    if found == "field":
        return f"{segments[0]}.{segments[1][1:]}"
    if found == "relation_type":
        return segments[1]
    export = f"{store}{segments[0]}:{'/'.join(segments[1:])}"
    return f"{export}#{section}" if found == "section" else export
