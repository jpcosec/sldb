"""`DocRef`: id de export de un documento sldb."""

from __future__ import annotations

from typing import Annotated

from pydantic import Field

# A document of sldb: its export id `Model:name` or its canonical address `st/Model/name`
# (AD10), each optionally prefixed by the alias of a linked store. The same forms sldb
# resolves in declared references; an id without the model part is not a reference.
DOC_REF_PATTERN = r"^(?:[A-Za-z0-9][A-Za-z0-9._-]*:)?(?:[A-Za-z_][A-Za-z0-9_]*:[^\s:]+|st/[A-Za-z_][A-Za-z0-9_]*/[^\s/:@#]+)$"
DocRef = Annotated[str, Field(pattern=DOC_REF_PATTERN)]
