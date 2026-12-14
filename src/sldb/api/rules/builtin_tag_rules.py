"""The built-in rule family `builtin:tag_namespace:<name>` (GD27, docs/architecture/tags.md):
the `tag_namespaces` of `store.yaml`, checked where the RuleDocs are (`on_write`, `on_check`,
`rules check`, `rules explain`) and reported as their findings (code `rules/<id>`).

On a document, the rule of namespace `<name>` holds when every tag `<name>:value` it carries
names a declared namespace and, with `anchored_by`, every tag the namespace requires for the
value (`TagNamespace.required`) is anchored by the `field` of a local document of `model`
(`TagNamespace.anchor_tag`), the document being written included. With `tag_models`, only the
documents of those models or of their descendants are checked (anchors are not filtered).
Without `tag_namespaces` the family reads nothing.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.api.rules.rule_graph_type import RuleGraph
from sldb.api.stores.store_declaration import declaration_path, load_declaration
from sldb.api.stores.tag_namespace import TagNamespace
from sldb.core.exceptions import SLDBDocumentTargetError
from sldb.store.semantic_tags import namespaced_tags

PREFIX = "builtin:tag_namespace:"

_DECLARED: dict[str, tuple[tuple[int, int, int], dict[str, TagNamespace], set[str]]] = {}


def _declared(store_path: Path) -> tuple[dict[str, TagNamespace], set[str]]:
    """`(tag namespaces, tag models)` of the declaration, validated once per file state:
    `load_declaration` revalidates the whole declaration (every include path included) on
    each call, and a batch of rule checks asked per document."""
    path = declaration_path(store_path)
    try:
        st = path.stat()
    except OSError:
        return {}, set()
    state = (st.st_ino, st.st_mtime_ns, st.st_size)
    hit = _DECLARED.get(str(path))
    if hit is None or hit[0] != state:
        declaration = load_declaration(store_path)
        hit = _DECLARED[str(path)] = (state, {ns.name: ns for ns in declaration.tag_namespaces}, set(declaration.tag_models))
    return hit[1], hit[2]


def tag_rules(store_path: Path) -> dict[str, TagNamespace]:
    """The declared namespaces by name; empty without a declaration or without the key."""
    return dict(_declared(store_path)[0])

def tag_scope(store_path: Path) -> set[str]:
    """The declared `tag_models`; empty (every document is in scope) without them."""
    return set(_declared(store_path)[1])

def in_scope(graph: RuleGraph, models: set[str], node: str) -> bool:
    """Whether the family checks `node`: no `tag_models`, or its model or a base among them."""
    item = graph.located(node)[1]
    return not models or bool(models & {item["model"], *item["base_models"]})

def explain(graph: RuleGraph, rule: str, node: str) -> dict[str, Any]:
    """`rules explain` of a built-in rule: its eval finding on `node`; no namespaces, no rule."""
    rules = tag_rules(graph.store_path)
    if not rules:
        raise SLDBDocumentTargetError(f"Unknown document target: {rule}")
    models, model = tag_scope(graph.store_path), graph.located(node)[1]["model"]
    found = evaluate(graph, rules, rule.removeprefix(PREFIX), node) if in_scope(graph, models, node) else _found(node, True, "model in tag_models", {"model": model, "tag_models": sorted(models)})
    return {"rule": rule, "subject": node, "finding": found}

def evaluate(graph: RuleGraph, rules: dict[str, TagNamespace], name: str, node: str) -> dict[str, Any]:
    """The eval finding (node, holds, clause, seen) of `builtin:tag_namespace:<name>` on `node`."""
    tags = [tag for namespace, tag in namespaced_tags(payload_of(graph, node)) if namespace == name]
    if name not in rules:
        return _found(node, not tags, "namespace declared", {"namespace": name, "tags": tags, "declared": sorted(rules)})
    if rules[name].anchored_by is None:
        return _found(node, True, "namespace declared", {"namespace": name, "tags": tags})
    missing = _missing(rules[name], tags, anchors_of(graph, rules[name]))
    clause = f"each prefix anchored by {rules[name].anchored_by['model']}.{rules[name].anchored_by['field']}"
    return _found(node, not missing, clause, {"namespace": name, "tags": tags, "missing": missing})

def anchors_of(graph: RuleGraph, namespace: TagNamespace) -> dict[str, str]:
    """Anchor tag -> export id of the local document of `anchored_by.model` whose `field`
    anchors that tag (`anchor_tag`), as `graph` reads it (a payload being written included)."""
    model, field = namespace.anchored_by["model"], namespace.anchored_by["field"]
    found: dict[str, str] = {}
    for node in sorted(graph.local | ({graph.override[0]} if graph.override else set())):
        item = graph.located(node)[1]
        tag = namespace.anchor_tag(item["payload"].get(field)) if model in (item["model"], *item["base_models"]) else None
        if tag is not None:
            found.setdefault(tag, node)
    return found

def payload_of(graph: RuleGraph, node: str) -> dict[str, Any]:
    """The payload `graph` reads for `node` (its projection, or the payload overriding it)."""
    return graph.located(node)[1]["payload"]


def _missing(namespace: TagNamespace, tags: list[str], anchors: dict[str, str]) -> list[str]:
    """The required tags without an anchor, top-down, once each."""
    missing: list[str] = []
    for tag in tags:
        missing += [t for t in namespace.required(tag) if t not in anchors and t not in missing]
    return missing


def _found(node: str, holds: bool, clause: str, seen: dict[str, Any]) -> dict[str, Any]:
    return {"node": node, "holds": "true" if holds else "false", "clause": clause, "seen": seen}
