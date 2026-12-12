"""Safe YAML loading that refuses a key given twice."""

from __future__ import annotations

import yaml


class UniqueKeyLoader(yaml.SafeLoader):
    """Safe YAML that refuses a key given twice (plain safe_load keeps the last one)."""


def _construct_mapping(loader: UniqueKeyLoader, node: yaml.MappingNode, deep: bool = False) -> dict:
    keys = [loader.construct_object(key, deep=deep) for key, _ in node.value]
    duplicates = []
    for key in keys:
        if keys.count(key) > 1 and key not in duplicates:
            duplicates.append(key)
    if duplicates:
        raise yaml.YAMLError(f"duplicate key: {duplicates}")
    return yaml.SafeLoader.construct_mapping(loader, node, deep=deep)


UniqueKeyLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _construct_mapping)
