"""Una tabla vacía no renderiza fila ni extrae dato inventado, y un marcador
`rev,dict` sobre un campo cuyo tipo es un `BaseModel` no emite el warning
falso de campo desconocido.

La fila basura que motivó la tarea: con la lista de filas vacía, el render
de la tabla de celdas caía al template de fila y producía `| [] | … |`,
que la extracción devolvía luego como un dato real.
"""

import logging

from pydantic import BaseModel, Field

from sldb.models.structured_doc import StructuredNLDoc
from sldb.stores.documents.records.flatten import flatten_payload
from sldb.stores.documents.records.map_fields import _field_template_line_map
from sldb.runtime.validation import extract_model_data, render_model_markdown


class CellTableDoc(StructuredNLDoc):
    """La forma histórica: marcadores reversibles en la fila template."""

    __template__ = """# ⸢rev•title⸥

| Command | Purpose |
| --- | --- |
| ⸢rev•commands⸥ | ⸢rev•purpose⸥ |
""".strip()

    title: str = Field(description="Title.")
    commands: list[dict[str, str]] = Field(description="Command reference rows.")


class ExplicitTableDoc(StructuredNLDoc):
    __template__ = """# ⸢rev•title⸥

⸢rev,table[name,state]•steps⸥
""".strip()

    title: str = Field(description="Title.")
    steps: list[dict[str, str]] = Field(description="Steps rows.")


class InferredTableDoc(StructuredNLDoc):
    __template__ = """# ⸢rev•title⸥

⸢rev,table•steps⸥
""".strip()

    title: str = Field(description="Title.")
    steps: list[dict[str, str]] = Field(description="Steps rows.")


class SingleRowTableDoc(StructuredNLDoc):
    """Una tabla de una sola fila escalar: no es una lista de filas."""

    __template__ = """# ⸢rev•title⸥

| a | b |
| --- | --- |
| ⸢rev•a⸥ | ⸢optrev•b⸥ |
""".strip()

    title: str = Field(description="Title.")
    a: str = Field(description="Required cell.")
    b: str | None = Field(default=None, description="Optional cell.")


class Meta(BaseModel):
    version: str = Field(description="Version.")
    status: str = Field(description="Status.")


class DictModelDoc(StructuredNLDoc):
    __template__ = """# ⸢rev•title⸥

```yaml
⸢rev,dict•meta⸥
```
""".strip()

    title: str = Field(description="Title.")
    meta: Meta = Field(description="Metadata model.")


# --- render de tabla vacía: solo encabezado y separador --------------------


def test_tabla_de_celdas_vacia_no_renderiza_fila_basura():
    rendered = render_model_markdown(CellTableDoc, {"title": "T", "commands": []})
    assert "| Command | Purpose |" in rendered
    assert "| --- | --- |" in rendered
    assert "[]" not in rendered
    assert "⸢" not in rendered
    # Sin fila template residual: tras el separador no hay más filas.
    lines = [line for line in rendered.splitlines() if line.startswith("|")]
    assert lines == ["| Command | Purpose |", "| --- | --- |"]


def test_tabla_explicita_vacia_no_renderiza_fila():
    rendered = render_model_markdown(ExplicitTableDoc, {"title": "T", "steps": []})
    lines = [line for line in rendered.splitlines() if line.startswith("|")]
    assert lines == ["| name | state |", "| --- | --- |"]


def test_tabla_inferida_vacia_no_renderiza_fila():
    rendered = render_model_markdown(InferredTableDoc, {"title": "T", "steps": []})
    assert "[]" not in rendered
    lines = [line for line in rendered.splitlines() if line.startswith("|")]
    assert lines == ["| |", "| --- |"]


def test_tabla_de_una_fila_escalar_sigue_renderizando_su_fila():
    rendered = render_model_markdown(
        SingleRowTableDoc, {"title": "T", "a": "A1", "b": None}
    )
    assert "| A1 |  |" in rendered


def test_tabla_de_celdas_con_filas_sigue_renderizando():
    payload = {
        "title": "T",
        "commands": [{"commands": "ls", "purpose": "list files"}],
    }
    rendered = render_model_markdown(CellTableDoc, payload)
    assert "| ls | list files |" in rendered


# --- extract de tabla vacía: lista vacía, ningún dato inventado ------------


def test_extract_de_tabla_de_celdas_solo_encabezado_da_lista_vacia():
    markdown = "# T\n\n| Command | Purpose |\n| --- | --- |\n"
    assert extract_model_data(CellTableDoc, markdown) == {
        "title": "T",
        "commands": [],
    }


def test_extract_de_tabla_explicita_solo_encabezado_da_lista_vacia():
    markdown = "# T\n\n| name | state |\n| --- | --- |\n"
    assert extract_model_data(ExplicitTableDoc, markdown) == {
        "title": "T",
        "steps": [],
    }


def test_extract_de_tabla_inferida_solo_encabezado_da_lista_vacia():
    markdown = "# T\n\n| |\n| --- |\n"
    assert extract_model_data(InferredTableDoc, markdown) == {
        "title": "T",
        "steps": [],
    }


def test_roundtrip_de_tabla_vacia_no_inventa_dato():
    for model, payload in [
        (CellTableDoc, {"title": "T", "commands": []}),
        (ExplicitTableDoc, {"title": "T", "steps": []}),
        (InferredTableDoc, {"title": "T", "steps": []}),
    ]:
        rendered = render_model_markdown(model, payload)
        assert extract_model_data(model, rendered) == payload


# --- rev,dict con un BaseModel: sin warning falso ---------------------------


def test_rev_dict_con_basemodel_no_emite_warning_de_campo_desconocido(caplog):
    payload = DictModelDoc(
        title="T", meta=Meta(version="1", status="ok")
    ).model_dump(mode="json")
    # El payload aplanado trae las hojas del modelo anidado, no el campo.
    known = {name for name, _ in flatten_payload(payload)}
    assert "meta" not in known
    with caplog.at_level(logging.WARNING, logger="sldb.stores.documents.records.map_fields"):
        result = _field_template_line_map(
            DictModelDoc.__template__, known_fields=known
        )
    assert result["meta"] == 4
    assert "references unknown field" not in caplog.text


def test_rev_dict_con_basemodel_roundtrip():
    payload = {"title": "T", "meta": {"version": "1", "status": "ok"}}
    rendered = render_model_markdown(DictModelDoc, payload)
    assert extract_model_data(DictModelDoc, rendered) == payload
