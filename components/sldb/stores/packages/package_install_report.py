"""What installing a package changed: the report `install_package` answers and the CLI prints."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class PackageInstallReport(BaseModel):
    """The outcome of one install: what the package added, what was already there, and what
    an update replaced. `changed` is False when a second install finds everything present."""

    package: str = Field(description="Name of the installed package.")
    applied: bool = Field(description="Whether the store was written; False for a dry run.")
    changed: bool = Field(description="Whether anything was added, updated or synced.")
    models_added: list[str] = Field(default_factory=list, description="Models this install registered.")
    models_present: list[str] = Field(default_factory=list, description="Declared models the store already had.")
    models_repointed: list[str] = Field(default_factory=list, description="Declared models the store registered under a class of the package itself, re-pointed to the generated one (documents untouched).")
    predicates_added: list[str] = Field(default_factory=list, description="Predicates this install declared.")
    predicates_present: list[str] = Field(default_factory=list, description="Declared predicates the store already had.")
    includes_added: list[str] = Field(default_factory=list, description="Include rules (`model:glob`) this install declared in the store.")
    includes_present: list[str] = Field(default_factory=list, description="Declared include rules the store already had.")
    tag_namespaces_added: list[str] = Field(default_factory=list, description="Tag namespaces this install declared in the store.")
    tag_namespaces_present: list[str] = Field(default_factory=list, description="Declared tag namespaces the store already had.")
    tag_models_added: list[str] = Field(default_factory=list, description="Tag-checked models this install declared in the store.")
    tag_models_present: list[str] = Field(default_factory=list, description="Declared tag-checked models the store already had.")
    seeds_added: list[str] = Field(default_factory=list, description="Seed/folder paths created.")
    seeds_updated: list[str] = Field(default_factory=list, description="Seed paths whose declaration this update replaced (a `managed` file is then rewritten by the scaffold).")
    seeds_present: list[str] = Field(default_factory=list, description="Seed/folder paths already in place, unchanged.")
    seeds_conflicts: list[str] = Field(default_factory=list, description="Seed/folder paths held by the wrong kind of entry; nothing was written there.")
    relation_types_seeded: list[str] = Field(default_factory=list, description="Builtin relation types this install wrote or refreshed (sldb seeds them; a package never declares them).")
    notations_synced: list[str] = Field(default_factory=list, description="Notation names synchronized into the store.")
    build: dict[str, Any] = Field(default_factory=dict, description="The `build_store` report of the applied install (empty on a dry run).")
