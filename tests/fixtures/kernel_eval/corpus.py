"""Deterministic synthetic workspace builder for sldb vs. kimun evaluation."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

from sldb import api
from tests.fixtures.kernel_eval.models import ReviewNoteDoc, SpecTaskDoc, WorkItemDoc

MODEL_DEFS: tuple[str, ...] = (
    "tests.fixtures.kernel_eval.models:WorkItemDoc",
    "tests.fixtures.kernel_eval.models:SpecTaskDoc",
    "tests.fixtures.kernel_eval.models:ReviewNoteDoc",
    "sldb.models.rule_doc:RuleDoc",
)


def _git(cwd: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args],
        cwd=cwd,
        check=True,
        capture_output=True,
        text=True,
    ).stdout


def _kimun_declarations() -> dict[str, str]:
    """Clojure declarations mirroring the synthetic domain with real kimun syntax."""
    core_clj = """\
(ns eval.core
  "Synthetic evaluation ontology, anchors, typed literals, and hooks.")

(relation depends-on "Work item A depends on work item B.")
(relation reviewed-by "Task A has review anchor B.")
(relation requires-review "Task A requires human review because of B.")
(relation tag-of "Entity A carries semantic tag B.")

(def-type GoalSection
  {:kind :section
   :non-blank? true
   :min-length 10})

^{:by "eval-suite"}
(depends-on (at "docs/items/task-beta.md" ["Beta task" "Goal"])
            (at "docs/items/item-alpha.md" ["Alpha base" "Summary"]))

^{:by "eval-suite"}
(reviewed-by (at "docs/items/task-beta.md")
             (at "docs/reviews/review-beta.md"))

(type-of (at "docs/items/task-beta.md" ["Beta task" "Goal"]) GoalSection)

^{:by "eval-suite"}
(tag-of task-beta #lang/es "evaluacion")

^{:by "eval-suite"}
(tag-of task-beta #xsd/date "2026-11-30")

^{:by "eval-suite"}
(def-hook guard-forbidden
  "Rejects writes to task-beta.md containing FORBIDDEN."
  {:on #{:before-write}
   :effect :reject
   :scope :calculate
   :run (fn [ctx]
          (when (and (= "docs/items/task-beta.md" (:subject ctx))
                     (clojure.string/includes? (:text ctx) "FORBIDDEN"))
            {:reject "synthetic task must not contain FORBIDDEN"}))})

^{:by "eval-suite"}
(def-hook propose-review-on-open
  "Proposes review whenever a depends-on proposition exists."
  {:on #{:manual}
   :effect :propose
   :scope :calculate
   :when [:find ?p :where [?p :prop/r "eval.core/depends-on"]]
   :run (fn [ctx]
          {:propositions [['requires-review 'task-beta "synthetic-check"]]
           :why "dependency present"})})
"""
    contract_clj = """\
(ns eval.contract
  "review-beta pinned part by part to the __contract__ fields of task-beta
   (id, status, depends_on, title, goal): kimun hashes each anchored part itself."
  {:by "eval-suite"})

(relation pins-contract "Review A is pinned to contract part B of its subject.")

(pins-contract (at "docs/reviews/review-beta.md")
               (at "docs/items/task-beta.md" [] {:type :opaque :n 1} {:in :yaml} {:key ["id"]}))
(pins-contract (at "docs/reviews/review-beta.md")
               (at "docs/items/task-beta.md" [] {:type :opaque :n 1} {:in :yaml} {:key ["status"]}))
(pins-contract (at "docs/reviews/review-beta.md")
               (at "docs/items/task-beta.md" [] {:type :opaque :n 1} {:in :yaml} {:key ["depends_on"]}))
(pins-contract (at "docs/reviews/review-beta.md")
               (at "docs/items/task-beta.md" ["Beta task"] {:type :heading :n 1}))
(pins-contract (at "docs/reviews/review-beta.md")
               (at "docs/items/task-beta.md" ["Beta task" "Goal"]))
"""
    return {"kimun/eval_core.clj": core_clj, "kimun/eval_contract.clj": contract_clj}


def _clj_str(text: str) -> str:
    """Clojure string literal for `text` (JSON string escapes are valid Clojure)."""
    return json.dumps(text, ensure_ascii=False)


def _kimun_projections() -> dict[str, str]:
    """`def-projection` declarations over the real `sldb/onto` Ring 1 package.

    The class and SHACL shape come from `sldb/onto` (hand-ported, not compiled from
    pydantic: that compiler is stage E2). The templates are the pydantic models'
    own `__template__` strings, which kimun's projection reads natively.
    """
    projections_clj = f"""\
(ns eval.projections
  "Document projections binding the synthetic Markdown files to sldb.onto classes and shapes."
  {{:iri "urn:kimun:eval:projections:" :how :declared :by "eval-suite"}}
  (:require [sldb.onto :as onto]
            [vocab.dcterms :as dcterms]
            [vocab.prov :as prov]))

(def work-item-template {_clj_str(WorkItemDoc.__template__)})

(def spec-task-template {_clj_str(SpecTaskDoc.__template__)})

(def review-note-template {_clj_str(ReviewNoteDoc.__template__)})

(def-projection WorkItemDoc
  "WorkItem Markdown documents under sldb.onto/WorkItemShape."
  {{:class sldb.onto/WorkItem
   :shape sldb.onto/WorkItemShape
   :template work-item-template
   :fields {{dcterms/identifier {{:key "id" :placement :frontmatter}}
            sldb.onto/status {{:key "status" :placement :frontmatter}}
            sldb.onto/tags {{:key "tags" :placement :frontmatter}}
            dcterms/requires {{:key "depends_on" :placement :frontmatter}}
            dcterms/title {{:key "title" :placement :title}}
            dcterms/abstract {{:key "summary" :placement :section :title "Summary"}}}}}})

(def-projection SpecTaskDoc
  "SpecTask Markdown documents under sldb.onto/SpecTaskShape."
  {{:class sldb.onto/SpecTask
   :shape sldb.onto/SpecTaskShape
   :template spec-task-template
   :fields {{dcterms/identifier {{:key "id" :placement :frontmatter}}
            sldb.onto/status {{:key "status" :placement :frontmatter}}
            prov/wasAttributedTo {{:key "owner" :placement :frontmatter}}
            sldb.onto/tags {{:key "tags" :placement :frontmatter}}
            dcterms/requires {{:key "depends_on" :placement :frontmatter}}
            dcterms/title {{:key "title" :placement :title}}
            sldb.onto/goal {{:key "goal" :placement :section :title "Goal"}}
            dcterms/abstract {{:key "summary" :placement :section :title "Summary"}}}}}})

(def-projection ReviewNoteDoc
  "ReviewNote Markdown documents under sldb.onto/ReviewNoteShape."
  {{:class sldb.onto/ReviewNote
   :shape sldb.onto/ReviewNoteShape
   :template review-note-template
   :fields {{dcterms/identifier {{:key "id" :placement :frontmatter}}
            dcterms/subject {{:key "subject" :placement :frontmatter}}
            sldb.onto/verdict {{:key "verdict" :placement :frontmatter}}
            dcterms/title {{:key "title" :placement :title}}}}}})

(onto/isa (files "docs/items/item-*.md") sldb.onto/WorkItem)
(onto/isa (files "docs/items/task-*.md") sldb.onto/SpecTask)
(onto/isa (files "docs/reviews/review-*.md") sldb.onto/ReviewNote)
"""
    return {"kimun/eval_projections.clj": projections_clj}


def build_synthetic_workspace(root: Path, *, sldb_src: Path, kimun_root: Path | None = None) -> dict[str, Any]:
    """Create a self-contained git repo with both sldb store docs and kimun declarations.

    With `kimun_root`, the real `sldb/onto` package of that kimun checkout is copied
    under `kimun/packages/` and the document projections over it are declared.
    """
    root.mkdir(parents=True, exist_ok=True)
    _git(root, "init", "-q")
    _git(root, "config", "user.email", "eval@synthetic.local")
    _git(root, "config", "user.name", "Synthetic Eval")

    py_path = str(sldb_src.parent)
    store = api.init_store(root).store_path
    for ref in MODEL_DEFS:
        api.add_model(store, ref, py_path)
    api.init_relations(store, py_path)

    docs_dir = root / "docs" / "items"
    reviews_dir = root / "docs" / "reviews"
    rules_dir = root / "docs" / "rules"

    # 1. Base WorkItemDoc (status with whitespace to exercise before-validator normalization).
    alpha_path = docs_dir / "item-alpha.md"
    api.create_document(
        store,
        "WorkItemDoc",
        alpha_path,
        {
            "id": "item-alpha",
            "title": "Alpha base",
            "status": "  OPEN ",
            "tags": ["type.eval.work_item"],
            "depends_on": [],
            "summary": "Base item summary for synthetic anchor checks.",
        },
        "item-alpha",
        py_path,
    )

    # 2. Derived SpecTaskDoc referencing item-alpha.
    beta_path = docs_dir / "task-beta.md"
    api.create_document(
        store,
        "SpecTaskDoc",
        beta_path,
        {
            "id": "task-beta",
            "title": "Beta task",
            "status": "active",
            "owner": "alice",
            "tags": ["type.eval.work_item.task"],
            "depends_on": ["WorkItemDoc:item-alpha"],
            "goal": "Demonstrate synthetic evaluation across sldb and kimun.",
            "summary": "Derived item referencing item-alpha.",
        },
        "task-beta",
        py_path,
    )
    # Add an extra undeclared Markdown section at the end to verify noise/tolerance.
    beta_path.write_text(
        beta_path.read_text(encoding="utf-8").rstrip() + "\n\n## Extra Notes\n\nUnmodeled section text.\n",
        encoding="utf-8",
    )
    api.update_store_indexes(store, py_path)

    # 3. SpecTaskDoc with a dangling reference to a nonexistent item.
    gamma_path = docs_dir / "task-gamma.md"
    api.create_document(
        store,
        "SpecTaskDoc",
        gamma_path,
        {
            "id": "task-gamma",
            "title": "Gamma dangling task",
            "status": "open",
            "owner": "bob",
            "tags": [],
            "depends_on": ["WorkItemDoc:missing-item"],
            "goal": "Verify dangling reference reporting in both engines.",
            "summary": "",
        },
        "task-gamma",
        py_path,
    )

    # 4. ReviewNoteDoc pinned via doc_anchor_value to SpecTaskDoc:task-beta.
    review_path = reviews_dir / "review-beta.md"
    api.create_document(
        store,
        "ReviewNoteDoc",
        review_path,
        {
            "id": "review-beta",
            "title": "Review for Beta task",
            "subject": "doc:SpecTaskDoc:task-beta",
            "verdict": "accepted",
        },
        "review-beta",
        py_path,
    )

    # 5. Synthetic RuleDocs covering equality, nonempty, model <=, any(...), anchor_state.
    api.create_document(
        store,
        "RuleDoc",
        rules_dir / "rule-has-goal.md",
        {
            "title": "rule-has-goal",
            "subject": "model <= SpecTaskDoc",
            "condition": "nonempty(goal) and owner != \"unassigned\"",
            "severity": "error",
            "moment": "on_check",
            "message": "SpecTaskDoc must declare a non-empty goal and assigned owner.",
        },
        "rule-has-goal",
        py_path,
    )
    api.create_document(
        store,
        "RuleDoc",
        rules_dir / "rule-reviewed-active.md",
        {
            "title": "rule-reviewed-active",
            "subject": "model <= SpecTaskDoc",
            "where": 'status = "active"',
            "condition": 'any(^subject: anchor_state = "intact" and verdict = "accepted")',
            "severity": "error",
            "moment": "on_check",
            "message": "Active SpecTaskDoc requires an intact accepted ReviewNoteDoc.",
        },
        "rule-reviewed-active",
        py_path,
    )

    # 6. Build initial edge index and materialize equivalent Clojure declarations for kimun.
    api.rebuild_edges(store, py_path)
    declarations = _kimun_declarations()
    if kimun_root is not None:
        shutil.copytree(
            kimun_root / "kimun" / "packages" / "sldb" / "onto",
            root / "kimun" / "packages" / "sldb" / "onto",
        )
        declarations.update(_kimun_projections())
    for rel_path, content in declarations.items():
        target = root / rel_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    _git(root, "add", "-A")
    _git(root, "commit", "-qm", "synthetic eval baseline")

    return {
        "root": root,
        "store": store,
        "pythonpath": py_path,
        "paths": {
            "alpha": alpha_path,
            "beta": beta_path,
            "gamma": gamma_path,
            "review": review_path,
            "kimun_core": root / "kimun" / "eval_core.clj",
        },
    }
