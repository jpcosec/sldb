"""Each store hash has one atom stating its purpose and consumers, the README
section is generated from those atoms, and the scoped docs no longer use the
deprecated single-letter names or describe the old YAML cascade."""
import re
from pathlib import Path


def _root() -> Path:
    for parent in Path(__file__).resolve().parents:
        if (parent / "README.md").is_file() and (parent / "docs" / "atoms").is_dir():
            return parent
    raise AssertionError("repo root not found")


ROOT = _root()

# (atom file, hash name that must be documented in it and in the README block)
HASHES = [
    ("source-hash.atom.md", "source_hash"),
    ("content-hash.atom.md", "content_hash"),
    ("field-hashes.atom.md", "field_hashes"),
    ("roster-hash.atom.md", "roster_hash"),
    ("contract-hash.atom.md", "contract_hash"),
    ("model-hash.atom.md", "model_hash"),
    ("store-hash.atom.md", "store_hash"),
    ("section-hashes.atom.md", "root_hash"),
]

SCOPED_DOCS = [
    "README.md",
    "docs/architecture/current-system-overview.md",
    "docs/architecture/derived-store-boundary.md",
    "docs/atoms/runtime-cache.atom.md",
]


def test_each_hash_has_an_atom_with_purpose_and_consumers():
    for atom, name in HASHES:
        path = ROOT / "docs/atoms" / atom
        assert path.is_file(), f"missing atom for {name}: {path}"
        text = path.read_text(encoding="utf-8")
        assert name in text, f"{atom} does not document {name}"
        assert "## Consumers" in text, f"{atom} does not name its consumers"


def test_readme_hash_section_is_generated_from_the_atoms():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    begin = readme.index("BEGIN GENERATED: store hash purposes")
    end = readme.index("END GENERATED: store hash purposes")
    block = readme[begin:end]
    for atom, name in HASHES:
        assert name in block, f"README generated block omits {name}"
        assert atom in block, f"README generated block does not cite {atom}"


def test_scoped_docs_do_not_use_the_deprecated_names_or_old_cascade():
    for rel in SCOPED_DOCS:
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert not re.search(r"\bhash_[a-d]\b", text), f"{rel} still uses a hash_a..hash_d name"
        assert "three-level" not in text.lower(), f"{rel} still says three-level"
        assert "four hashes" not in text.lower(), f"{rel} still says four hashes"


def test_current_overview_matches_the_derived_store_boundary():
    text = (ROOT / "docs/architecture/current-system-overview.md").read_text(encoding="utf-8")
    assert "index.sqlite" in text
    assert "store.yaml" in text
    assert ".sldb/core/store_index.yaml" not in text
    assert ".sldb/runtime/" not in text


def test_derived_boundary_points_at_the_hash_atoms():
    text = (ROOT / "docs/architecture/derived-store-boundary.md").read_text(encoding="utf-8")
    assert "docs/atoms/source-hash.atom.md" in text
