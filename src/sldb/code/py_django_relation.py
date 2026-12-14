"""La relación Django de una llamada a un campo relacional: a qué modelo apunta y por qué vía se supo."""

from __future__ import annotations

from typing import Any

_RELATIONAL_FIELDS = {"ForeignKey", "OneToOneField", "ManyToManyField"}


def django_relation(call: dict[str, Any] | None, owner_q: str, ctx: dict[str, Any]) -> dict[str, Any] | None:
    """`{kind, target, status, via, source}` of a relational Django field call, or None for any other call.

    The destination is the call's first positional argument (or its `to=` keyword): a literal `'app.Model'`
    or `'self'`, a direct reference to a class extracted from the same file or through one of its imports,
    or `settings.<NAME>` whose literal string value a scanned `settings.py` declares (`ctx["settings"]`).
    Anything else stays `{"target": None, "status": "unresolved", "via": None}` with `source` the written
    argument, so a destination is never guessed.
    """
    shell = _relation_shell(call)
    if shell is None:
        return None
    _kind, arg, out = shell
    if arg is None:
        return out
    owner_id = _owner_id(ctx.get("module", ""), owner_q)
    return _literal_destination(arg, out, owner_id) or _written_destination(arg, out, owner_id, ctx)


def _relation_shell(call: dict[str, Any]) -> tuple[str, dict | None, dict] | None:
    """`(kind, arg, out)` de una llamada a un campo relacional, o None para cualquier otra llamada."""
    if call is None:
        return None
    kind = call["func"].rsplit(".", 1)[-1]
    if kind not in _RELATIONAL_FIELDS:
        return None
    arg = call["args"][0] if call["args"] else call["kwargs"].get("to")
    out: dict[str, Any] = {"kind": kind, "target": None, "status": "unresolved", "via": None,
                           "source": arg["text"] if arg is not None else None}
    return kind, arg, out


def _owner_id(module: str, owner_q: str) -> str | None:
    """El id de la clase dueña del campo, tal como la nombra el escaneo, o None sin módulo ni dueña."""
    return f"{module}.{owner_q}" if module and owner_q else owner_q or None


def _literal_destination(arg: dict, out: dict, owner_id: str | None) -> dict | None:
    """El destino cuando el argumento es ya un string: `'self'` o un literal `'app.Model'`."""
    if not isinstance(arg.get("value"), str):
        return None
    value = arg["value"]
    if value == "self" and owner_id:
        return {**out, "target": owner_id, "status": "resolved", "via": "self"}
    return {**out, "target": value, "status": "resolved", "via": "literal"} if "." in value else out


def _written_destination(arg: dict, out: dict, owner_id: str | None, ctx: dict) -> dict:
    """El destino de un argumento escrito como referencia: `self`, `settings.<NAME>`, una clase o un import."""
    written = ".".join(part.strip() for part in arg["text"].split("."))
    if written == "self" and owner_id:
        return {**out, "target": owner_id, "status": "resolved", "via": "self"}
    parts = written.split(".")
    if parts[0] == "settings" and len(parts) == 2:
        return _settings_destination(parts[1], out, ctx)
    return _referenced_destination(written, parts, out, ctx)


def _settings_destination(name: str, out: dict, ctx: dict) -> dict:
    """El destino que un `settings.py` escaneado declara para `name`, si declara un string no vacío."""
    value = ctx.get("settings", {}).get(name)
    return {**out, "target": value, "status": "resolved", "via": "settings"} if isinstance(value, str) and value else out


def _referenced_destination(written: str, parts: list[str], out: dict, ctx: dict) -> dict:
    """El destino de una referencia a una clase del archivo o a través de uno de sus imports."""
    target = ctx.get("classes", {}).get(written) or ctx.get("class_names", {}).get(parts[-1])
    if target is None and parts[0] in ctx.get("imports", {}):
        target = ".".join([ctx["imports"][parts[0]], *parts[1:]])
    return {**out, "target": target, "status": "resolved", "via": "reference"} if target else out
