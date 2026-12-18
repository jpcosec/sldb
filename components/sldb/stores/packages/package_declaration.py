"""What a consumer package declares: its models, predicates, notations and seed documents.

A package (the plugin side of the contract in `docs/architecture/packages.md`) describes
itself as data — a dict, a YAML file or the object its `sldb.plugins` entry point loads:

```yaml
name: my_package
models: ["my_package.models:ItemDoc"]
predicates:
  owns: {axis: possessive, description: "The owner holds the item."}
folders: ["items"]
seeds:
  - path: items/welcome.md
    document: {model: ItemDoc, name: welcome, payload: {title: Welcome}}
notations: ["pkg:my_package/notation.yml"]
```

`install_package` merges this into the store's declaration (`.sldb/store.yaml`) and builds
the store from it; rules and a screen's composition travel as seed documents of their
models (a `RuleDoc`, a `ViewDoc`, whichever model the package registers for its screen),
rendered and tracked like any other seed, and sldb never imports the package to read the
declaration beyond what it names. Models: `module:Class`, `{ref, canonical}`, or as data in `declared_models` (`package_declared_models`).
"""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import AfterValidator, AliasChoices, BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

from sldb.stores.packages.package_model import PackageModel
from sldb.stores.schema.model_create.model_declaration import ModelDeclaration
from sldb.stores.seed import Seed
from sldb.stores.tag_namespace import TagNamespace, unique_namespaces


class PackageDeclaration(BaseModel):
    """The whole contribution of one package, as data. Unknown keys are refused by name."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(description="Package name; the install report and conflicts name it.")
    models: list[PackageModel] = Field(default_factory=list, description="Models to register, `module:Class` or `{ref, canonical}`.")
    declared_models: list[ModelDeclaration] = Field(default_factory=list, description="Models declared as data (`ModelDeclaration`: fields, template, `base`); the install generates and registers them.")
    predicates: dict[str, dict[str, str]] = Field(default_factory=dict, description="Predicate (relation type) name -> `{axis, description}`, as `store.yaml` declares them.")
    include: list[dict[str, Any]] = Field(default_factory=list, validation_alias=AliasChoices("include", "includes"), description="`store.yaml` include rules (`{model, glob}` or `{model, paths}`), applied by the install's build.")
    tag_models: list[str] = Field(default_factory=list, description="Models the store's tag namespaces check, as `store.yaml` declares them.")
    tag_namespaces: Annotated[list[TagNamespace], AfterValidator(unique_namespaces)] = Field(default_factory=list, description="Tag namespaces the store declares (`{name, hierarchical, folder_axis, anchored_by}`), as `store.yaml` declares them.")
    folders: list[str] = Field(default_factory=list, description="Directories the install creates, relative to the project root.")
    seeds: list[Seed] = Field(default_factory=list, description="Files the install scaffolds from a declared source; `document` seeds (rules, screens, any model) are rendered and tracked.")
    notations: list[str] = Field(default_factory=list, description="Notations to synchronize (`sldb.api.sync_notation` name or path, `pkg:` templates included), after the models are registered.")

    @field_validator("models", mode="before")
    @classmethod
    def _models_as_models(cls, value: Any) -> Any:
        """A plain `module:Class` string in the list stands for `{ref}`."""
        if isinstance(value, list):
            return [{"ref": item} if isinstance(item, str) else item for item in value]
        return value

    @model_validator(mode="after")
    def _unique(self) -> PackageDeclaration:
        names = [m.name for m in self.models] + [m.name for m in self.declared_models]
        if len(names) != len(set(names)):
            raise ValueError(f"package {self.name!r} declares a model twice: {sorted(n for n in names if names.count(n) > 1)}")
        paths = [s.path for s in self.seeds]
        if len(paths) != len(set(paths)):
            raise ValueError(f"package {self.name!r} declares a seed path twice: {sorted(p for p in paths if paths.count(p) > 1)}")
        return self


def as_declaration(data: Any, *, name: str | None = None) -> PackageDeclaration:
    """A declaration from a dict, a `PackageDeclaration`, or a callable returning either.

    `name` (the entry point or file it was found by) fills a missing `name` key."""
    if callable(data) and not isinstance(data, (dict, PackageDeclaration)):
        data = data()
    declaration = _declaration_of(data, name)
    if name and not declaration.name:
        declaration = declaration.model_copy(update={"name": name})
    return declaration


def _declaration_of(data: Any, name: str | None) -> PackageDeclaration:
    """`data` as a declaration: itself, or validated from a dict.

    Raises:
        ValueError: `data` is neither, or the dict is not a valid declaration.
    """
    if isinstance(data, PackageDeclaration):
        return data
    if isinstance(data, dict):
        return _validated(data, name)
    raise ValueError(f"a package declaration is a dict or PackageDeclaration, not {type(data).__name__}")


def _validated(data: dict[str, Any], name: str | None) -> PackageDeclaration:
    """A declaration validated from a dict; `name` fills a missing `name` key.

    Raises:
        ValueError: the dict is not a valid declaration.
    """
    payload = dict(data)
    if name and "name" not in payload:
        payload["name"] = name
    try:
        return PackageDeclaration.model_validate(payload)
    except ValidationError as exc:
        raise ValueError(f"invalid package declaration from {name or 'dict'}: {exc}") from exc
