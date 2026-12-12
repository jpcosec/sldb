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
rendered and tracked like any other seed. sldb never imports the package to read the
declaration beyond what the declaration itself names: the direction is package -> sldb.

The model list accepts the plain `module:Class` string or `{ref, canonical}`.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

from sldb.api.stores.seed import Seed


class PackageModel(BaseModel):
    """One model the package registers: a `module:Class` reference. `canonical` marks it
    as the canonical model of its family, as `sldb models add --canonical` does."""

    model_config = ConfigDict(extra="forbid")

    ref: str = Field(description="`module:ClassName` reference of a StructuredNLDoc subclass.")
    canonical: bool = Field(default=False, description="Whether this is the canonical model of its family.")

    @property
    def name(self) -> str:
        """The model name documents are tracked under: the class name."""
        return self.ref.rsplit(":", 1)[-1]

    @field_validator("ref")
    @classmethod
    def _ref_shape(cls, value: str) -> str:
        module, sep, klass = value.partition(":")
        if not sep or not module or not klass or not klass.isidentifier():
            raise ValueError(f"a package model is written module:Class, not {value!r}")
        return value


class PackageDeclaration(BaseModel):
    """The whole contribution of one package, as data. Unknown keys are refused by name."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(description="Package name; the install report and conflicts name it.")
    models: list[PackageModel] = Field(default_factory=list, description="Models to register, `module:Class` or `{ref, canonical}`.")
    predicates: dict[str, dict[str, str]] = Field(default_factory=dict, description="Predicate (relation type) name -> `{axis, description}`, as `store.yaml` declares them.")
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
        names = [m.name for m in self.models]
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
    if isinstance(data, PackageDeclaration):
        declaration = data
    elif isinstance(data, dict):
        payload = dict(data)
        if name and "name" not in payload:
            payload["name"] = name
        try:
            declaration = PackageDeclaration.model_validate(payload)
        except ValidationError as exc:
            raise ValueError(f"invalid package declaration from {name or 'dict'}: {exc}") from exc
    else:
        raise ValueError(f"a package declaration is a dict or PackageDeclaration, not {type(data).__name__}")
    if name and not declaration.name:
        declaration = declaration.model_copy(update={"name": name})
    return declaration
