"""Relational Django fields carry their destination in `attrs.django_relation`: resolved from a literal
`'app.Model'`, a direct class reference, or `settings.AUTH_USER_MODEL` read in a `settings.py` of the
scanned tree; anything else is marked `unresolved`, never guessed.
Skipped without the `[code]` extra."""

from __future__ import annotations

from pathlib import Path

import pytest

from sldb.code.runtime import available
from sldb.code.scan import scan_file, scan_tree

pytestmark = pytest.mark.skipif(not available(), reason="tree-sitter runtime not installed (extra [code])")

MODELS = '''\
from django.conf import settings
from django.db import models


class Tag(models.Model):
    pass


class Post(models.Model):
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    editor = models.ForeignKey("accounts.User", on_delete=models.CASCADE)
    reviewer = models.OneToOneField(to="accounts.User", on_delete=models.CASCADE)
    tags = models.ManyToManyField(Tag)
    parent = models.ForeignKey("self", on_delete=models.CASCADE, null=True)
    ghost = models.ForeignKey(MysteryThing, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
'''


def _tree(tmp_path: Path, extra: dict[str, str] | None = None) -> dict[str, dict]:
    files = {
        "proj/settings.py": "AUTH_USER_MODEL = 'accounts.User'\n",
        "blog/models.py": MODELS,
        "accounts/models.py": "from django.db import models\n\n\nclass User(models.Model):\n    pass\n",
    }
    files.update(extra or {})
    for rel, text in files.items():
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return {f["id"]: f for f in scan_tree(tmp_path)}


def _relation(facts: dict[str, dict], field: str) -> dict:
    return facts[f"blog.models.Post.{field}"]["attrs"]["django_relation"]


def test_settings_literal_destination_resolves_to_app_model(tmp_path):
    facts = _tree(tmp_path)
    assert _relation(facts, "author") == {"kind": "ForeignKey", "target": "accounts.User", "status": "resolved",
                                          "via": "settings", "source": "settings.AUTH_USER_MODEL"}


def test_literal_to_keyword_and_self_destinations(tmp_path):
    facts = _tree(tmp_path)
    assert _relation(facts, "editor") == {"kind": "ForeignKey", "target": "accounts.User", "status": "resolved",
                                          "via": "literal", "source": "'accounts.User'"}
    assert _relation(facts, "reviewer") == {"kind": "OneToOneField", "target": "accounts.User", "status": "resolved",
                                            "via": "literal", "source": "'accounts.User'"}
    assert _relation(facts, "parent") == {"kind": "ForeignKey", "target": "blog.models.Post", "status": "resolved",
                                          "via": "self", "source": "'self'"}


def test_direct_reference_to_an_extracted_class(tmp_path):
    facts = _tree(tmp_path)
    assert _relation(facts, "tags") == {"kind": "ManyToManyField", "target": "blog.models.Tag", "status": "resolved",
                                        "via": "reference", "source": "Tag"}


def test_direct_reference_through_an_import(tmp_path):
    facts = _tree(tmp_path, {"blog/models.py": MODELS.replace(
        "from django.db import models\n", "from django.db import models\n\nfrom ..accounts.models import User as AccountUser\n"
    ).replace("models.ForeignKey(MysteryThing, on_delete=models.CASCADE)",
              "models.ForeignKey(AccountUser, on_delete=models.CASCADE)")})
    assert _relation(facts, "ghost") == {"kind": "ForeignKey", "target": "accounts.models.User", "status": "resolved",
                                         "via": "reference", "source": "AccountUser"}


def test_unresolvable_destination_is_marked_unresolved(tmp_path):
    facts = _tree(tmp_path)
    assert _relation(facts, "ghost") == {"kind": "ForeignKey", "target": None, "status": "unresolved",
                                         "via": None, "source": "MysteryThing"}
    assert "django_relation" not in facts["blog.models.Post.title"]["attrs"]


def test_settings_without_a_literal_value_stays_unresolved(tmp_path):
    facts = _tree(tmp_path, {"proj/settings.py": "AUTH_USER_MODEL = build_from_env()\n"})
    assert _relation(facts, "author") == {"kind": "ForeignKey", "target": None, "status": "unresolved",
                                          "via": None, "source": "settings.AUTH_USER_MODEL"}


def test_a_single_scanned_file_reads_the_settings_of_the_tree(tmp_path):
    _tree(tmp_path)
    facts = {f["id"]: f for f in scan_file("blog/models.py", tmp_path)}
    assert facts["blog.models.Post.author"]["attrs"]["django_relation"]["target"] == "accounts.User"
