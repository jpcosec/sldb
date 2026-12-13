"""sldb's own anchor to code (docs/architecture/anchoring.md §5, owner's decision 1).

Grounds a claim in a code symbol or a Markdown/text section and keeps what it saw of it: one
fingerprint per node (signature, shape, docstring, body). pron's `AnchorDoc` is a lexicon alias and stays as it is;
verifying is this model's job. A document of this model is `theorem` by authority: derived
from a source it names in `ref`.
"""

from __future__ import annotations

from typing import Any

from pydantic import Field

from sldb.models.structured_doc import StructuredNLDoc


class CodeAnchorDoc(StructuredNLDoc):
    __authority__ = "theorem"
    __semantics__ = {
        "type": ["knowledge", "anchor", "code"],
        "workspace": ["knowledge", "anchors"],
    }
    __template__ = """---
ref: ⸢rev•ref⸥
kind: ⸢rev•kind⸥
seen: ⸢rev,dict•seen⸥
normalization: ⸢rev•normalization⸥
recorded_with: ⸢rev•recorded_with⸥
selection: ⸢optrev,dict•selection⸥
annotation: ⸢optrev,dict•annotation⸥
history: ⸢optrev,list•history⸥
tags: ⸢optrev,list•tags⸥
---

# ⸢render•ref⸥

## Claim

⸢rev•claim⸥
""".strip()

    ref: str = Field(description="`code:<path>::<qualified_name>` or `<path>#<section>`: the symbol or text section the claim stands on, resolved by name.")
    kind: str = Field(description="What the anchored node was when recorded: module | class | function | method | section | document.")
    seen: dict[str, Any] = Field(description="One fingerprint per node as recorded: signature, shape, docstring (null when none) and body.")
    normalization: int = Field(description="Version of the fingerprint rules the anchor was recorded under (code-anchoring.md §3).")
    recorded_with: str = Field(description="The scanner that produced `seen`, e.g. `treesitter-symbols/1 (tree-sitter-python 0.25)` for code or `markdown-sections/1 (...)` for text.")
    selection: dict[str, Any] | None = Field(default=None, description="The selection this anchor was recorded from, with the exact quote of the span; null when recorded by ref.")
    annotation: dict[str, Any] | None = Field(default=None, description="W3C Web Annotation (TextQuoteSelector and FragmentSelector RFC 5147) of the selection; null when recorded by ref.")
    history: list[dict[str, Any]] = Field(default_factory=list, description="What happened to the reference, never erased: `{event: reconnected, from, to, at}`, `{event: recorded, at}`.")
    tags: list[str] = Field(default_factory=list, description="Categories (semantic tags) the anchored code belongs to; a document pointing at one of them, or a tag above it, covers this code (`anchors_resolve`).")
    claim: str = Field(description="What is being said because of this symbol: the statement the anchor grounds.")
