#!/usr/bin/env python3
"""Reporte de gobernabilidad por módulo: síntomas medidos, no opiniones.

Solo lectura. Agrupa los archivos de `src/sldb` por eje de `contracts/layers.toml`
(el mismo mapa que `tools/check_axes.py --map`) o por paquete, y para cada grupo
mide:

- complejidad ciclomática y mantenibilidad (`radon`), funciones con 5 y 8
  parámetros o más (`lizard`), clases de baja cohesión (`cohesion`);
- D1, parámetros repetidos: conjuntos de 3 o más nombres de parámetro que
  aparecen completos en 3 o más funciones del grupo (candidato a clase más
  métodos u objeto de parámetros);
- D2, despacho por tipo: cadenas `if`/`elif` (o `match`) de 3 o más ramas que
  comparan la misma expresión con literales distintos, cadenas de 3 o más
  `isinstance` sobre la misma expresión y diccionarios literales de 3 o más
  entradas con clave string y valor función, lambda o clase (candidato a
  polimorfismo);
- D3, recursos en el fondo: llamadas que abren el store, leen configuración o
  el entorno dentro de funciones que no son entrada de una cara, e imports
  dentro de funciones (candidato a inyección).

La misma entrada da la misma salida: todo se ordena antes de imprimir.
Plan y definiciones: `desk/drawer/plans/medir-gobernabilidad/README.md`.

    python tools/governability.py                    # tabla por eje
    python tools/governability.py --by package       # tabla por paquete
    python tools/governability.py --findings D1 --module documentos
    python tools/governability.py --json > reporte.json
"""

from __future__ import annotations

import argparse
import ast
import json
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_axes import SRC, load, owner_map  # noqa: E402

#: Umbrales del plan (README, "Lo que falta construir").
MIN_SET, MIN_FUNCS = 3, 3
MIN_BRANCHES, MIN_ENTRIES = 3, 3
LOW_COHESION = 50.0

#: Llamadas que obtienen un recurso global (D3). `Path.cwd` y `os.getenv` se
#: reconocen por su forma `X.attr`; el resto por el nombre llamado.
RESOURCE_CALLS = {"open_store", "get_store_context", "load_store_index", "get_config"}
RESOURCE_ATTRS = {("Path", "cwd"), ("os", "getenv"), ("os", "environ")}

#: Entradas de una cara: ahí obtener recursos es lo correcto.
FACE_ENTRY_PREFIXES = ("cli/commands/", "cli/serve/")


def is_face_entry(rel: str) -> bool:
    if rel.startswith(FACE_ENTRY_PREFIXES):
        return True
    parts = rel.split("/")
    return len(parts) == 3 and parts[0] == "mcp" and parts[2] == "tools.py"


# ---------------------------------------------------------------- agrupación


def group_of(rel: str, owner: dict[str, str], by: str) -> str:
    if by == "package":
        parts = rel.split("/")
        return parts[0] if len(parts) > 1 else "(raíz)"
    if rel in owner:
        return owner[rel]
    top = rel.split("/")[0]
    return f"({top})" if "/" in rel else "(raíz)"


def source_files(root: Path = SRC) -> list[Path]:
    return sorted(p for p in root.rglob("*.py") if p.is_file())


# ---------------------------------------------------------------- D1


def _params(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> frozenset[str]:
    a = fn.args
    names = [x.arg for x in (*a.posonlyargs, *a.args, *a.kwonlyargs)]
    return frozenset(n for n in names if n not in ("self", "cls"))


def functions_with_params(tree: ast.AST, rel: str) -> dict[str, frozenset[str]]:
    """`ruta:línea:nombre` de cada función con al menos MIN_SET parámetros."""
    out = {}
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            params = _params(node)
            if len(params) >= MIN_SET:
                out[f"{rel}:{node.lineno}:{node.name}"] = params
    return out


def repeated_param_sets(funcs: dict[str, frozenset[str]]) -> list[dict]:
    """Conjuntos cerrados de parámetros compartidos por MIN_FUNCS funciones o más.

    Un conjunto es cerrado si es la intersección de todas las funciones que lo
    contienen: así no se informa cada subconjunto de un mismo grupo. Se obtienen
    cerrando bajo intersección las intersecciones de a pares.
    """
    sigs = sorted(set(funcs.values()), key=sorted)
    found: set[frozenset[str]] = set()
    for i, a in enumerate(sigs):
        for b in sigs[i + 1:]:
            common = a & b
            if len(common) >= MIN_SET:
                found.add(common)
    for sig, count in _counts(funcs).items():
        if count >= 2:
            found.add(sig)
    frontier = set(found)
    while frontier:
        new = {x & y for x in frontier for y in found if len(x & y) >= MIN_SET} - found
        found |= new
        frontier = new
    result = []
    for s in found:
        members = sorted(name for name, p in funcs.items() if s <= p)
        if len(members) >= MIN_FUNCS:
            result.append({"params": sorted(s), "functions": members})
    return sorted(result, key=lambda r: (-len(r["functions"]) * len(r["params"]), r["params"]))


def _counts(funcs: dict[str, frozenset[str]]) -> dict[frozenset[str], int]:
    counts: dict[frozenset[str], int] = defaultdict(int)
    for p in funcs.values():
        counts[p] += 1
    return counts


# ---------------------------------------------------------------- D2


def _literal_compared(test: ast.expr) -> tuple[str, object] | None:
    """(expresión, literal) si `test` es `E == literal` o `literal == E`."""
    if not (isinstance(test, ast.Compare) and len(test.ops) == 1 and isinstance(test.ops[0], ast.Eq)):
        return None
    left, right = test.left, test.comparators[0]
    if isinstance(right, ast.Constant) and not isinstance(left, ast.Constant):
        return ast.dump(left), right.value
    if isinstance(left, ast.Constant) and not isinstance(right, ast.Constant):
        return ast.dump(right), left.value
    return None


def _isinstance_subject(test: ast.expr) -> str | None:
    if (isinstance(test, ast.Call) and isinstance(test.func, ast.Name)
            and test.func.id == "isinstance" and len(test.args) == 2):
        return ast.dump(test.args[0])
    return None


def _if_chain(node: ast.If) -> list[ast.expr]:
    tests = [node.test]
    while len(node.orelse) == 1 and isinstance(node.orelse[0], ast.If):
        node = node.orelse[0]
        tests.append(node.test)
    return tests


def _elif_nodes(tree: ast.AST) -> set[int]:
    inner = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.If) and len(node.orelse) == 1 and isinstance(node.orelse[0], ast.If):
            inner.add(id(node.orelse[0]))
    return inner


def _longest_run(keys: list[str | None]) -> tuple[str | None, int]:
    """La clave más repetida entre las ramas de la cadena, con su cuenta."""
    counts: dict[str, int] = defaultdict(int)
    for k in keys:
        if k is not None:
            counts[k] += 1
    if not counts:
        return None, 0
    key = min(counts, key=lambda k: (-counts[k], k))
    return key, counts[key]


def dispatch_chains(tree: ast.AST, rel: str) -> list[dict]:
    out = []
    elifs = _elif_nodes(tree)
    for node in ast.walk(tree):
        if isinstance(node, ast.If) and id(node) not in elifs:
            tests = _if_chain(node)
            lits = [_literal_compared(t) for t in tests]
            subject, _ = _longest_run([x[0] if x else None for x in lits])
            distinct = {repr(x[1]) for x in lits if x and x[0] == subject}
            if len(distinct) >= MIN_BRANCHES:
                out.append({"where": f"{rel}:{node.lineno}", "kind": "if-literal", "branches": len(distinct)})
            _, n = _longest_run([_isinstance_subject(t) for t in tests])
            if n >= MIN_BRANCHES:
                out.append({"where": f"{rel}:{node.lineno}", "kind": "isinstance", "branches": n})
        elif isinstance(node, ast.Match):
            values = [c.pattern for c in node.cases if isinstance(c.pattern, ast.MatchValue)]
            if len(values) >= MIN_BRANCHES:
                out.append({"where": f"{rel}:{node.lineno}", "kind": "match-literal", "branches": len(values)})
    return out


def _callable_names(tree: ast.Module) -> set[str]:
    """Nombres que en este archivo son función o clase: definidos o importados.

    Un nombre importado en MAYÚSCULAS se toma como constante, no como callable.
    """
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, ast.ImportFrom):
            for alias in node.names:
                name = alias.asname or alias.name
                if not name.isupper():
                    names.add(name)
    return names


def _is_callable_value(value: ast.expr, callables: set[str]) -> bool:
    if isinstance(value, ast.Lambda):
        return True
    if isinstance(value, ast.Name):
        return value.id in callables
    if isinstance(value, ast.Attribute):
        return not value.attr.isupper()
    return False


def handler_dicts(tree: ast.Module, rel: str) -> list[dict]:
    callables = _callable_names(tree)
    out = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Dict) or len(node.keys) < MIN_ENTRIES:
            continue
        keys_ok = all(isinstance(k, ast.Constant) and isinstance(k.value, str) for k in node.keys)
        if keys_ok and all(_is_callable_value(v, callables) for v in node.values):
            out.append({"where": f"{rel}:{node.lineno}", "kind": "handler-dict", "branches": len(node.keys)})
    return out


# ---------------------------------------------------------------- D3


def _type_checking_ranges(tree: ast.AST) -> set[int]:
    lines = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.If) and "TYPE_CHECKING" in ast.dump(node.test):
            for child in node.body:
                lines.update(range(child.lineno, (child.end_lineno or child.lineno) + 1))
    return lines


def _resource_name(node: ast.AST) -> str | None:
    if isinstance(node, ast.Call):
        f = node.func
        if isinstance(f, ast.Name) and f.id in RESOURCE_CALLS:
            return f.id
        if isinstance(f, ast.Attribute) and f.attr in RESOURCE_CALLS:
            return f.attr
    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
        if (node.value.id, node.attr) in RESOURCE_ATTRS:
            return f"{node.value.id}.{node.attr}"
    return None


def deep_resources(tree: ast.AST, rel: str) -> list[dict]:
    if is_face_entry(rel):
        return []
    skip = _type_checking_ranges(tree)
    out = []
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for node in ast.walk(fn):
            if node is not fn and isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            name = _resource_name(node)
            if name is None and isinstance(node, (ast.Import, ast.ImportFrom)) and node.lineno not in skip:
                name = "import"
            if name is not None:
                out.append({"where": f"{rel}:{node.lineno}", "function": fn.name, "kind": name})
    return _dedupe(out)


def _dedupe(items: list[dict]) -> list[dict]:
    """Una llamada dentro de una función anidada se ve desde las dos: contarla una vez."""
    seen, out = set(), []
    for item in sorted(items, key=lambda i: (i["where"], i["kind"], i["function"])):
        key = (item["where"], item["kind"])
        if key not in seen:
            seen.add(key)
            out.append(item)
    return out


# ---------------------------------------------------------------- métricas


@dataclass
class Group:
    files: int = 0
    cc: list[int] = field(default_factory=list)
    mi: list[float] = field(default_factory=list)
    params: list[int] = field(default_factory=list)
    classes: int = 0
    low_cohesion: list[str] = field(default_factory=list)
    signatures: dict[str, frozenset[str]] = field(default_factory=dict)
    d2: list[dict] = field(default_factory=list)
    d3: list[dict] = field(default_factory=list)


def measure_file(path: Path, rel: str, g: Group) -> None:
    from cohesion.module import Module
    from lizard import analyze_file
    from radon.complexity import sorted_results, cc_visit
    from radon.metrics import mi_visit

    text = path.read_text(encoding="utf-8")
    tree = ast.parse(text)
    g.files += 1
    for block in sorted_results(cc_visit(text)):
        if type(block).__name__ == "Function":
            g.cc.append(block.complexity)
    g.mi.append(mi_visit(text, multi=True))
    g.params.extend(f.parameter_count for f in analyze_file(str(path)).function_list)
    mod = Module(tree)
    for cls in mod.classes():
        if len(mod.functions(cls)) >= 2 and mod.class_variables(cls):
            g.classes += 1
            if mod.class_cohesion_percentage(cls) < LOW_COHESION:
                g.low_cohesion.append(f"{rel}:{cls}")
    g.signatures.update(functions_with_params(tree, rel))
    g.d2.extend(dispatch_chains(tree, rel) + handler_dicts(tree, rel))
    g.d3.extend(deep_resources(tree, rel))


def build(by: str = "axis", root: Path = SRC) -> dict[str, dict]:
    owner, _ = owner_map(load().get("axis", []))
    groups: dict[str, Group] = defaultdict(Group)
    for path in source_files(root):
        rel = str(path.relative_to(root))
        measure_file(path, rel, groups[group_of(rel, owner, by)])
    return {name: summarize(g) for name, g in sorted(groups.items()) if g.files}


def summarize(g: Group) -> dict:
    d1 = repeated_param_sets(g.signatures)
    return {
        "files": g.files,
        "functions": len(g.cc),
        "cc_mean": round(sum(g.cc) / len(g.cc), 2) if g.cc else 0.0,
        "cc_ge_10": sum(c >= 10 for c in g.cc),
        "mi_min": round(min(g.mi), 1) if g.mi else None,
        "functions_lizard": len(g.params),
        "params_ge_5": sum(p >= 5 for p in g.params),
        "params_ge_8": sum(p >= 8 for p in g.params),
        "classes": g.classes,
        "low_cohesion": sorted(g.low_cohesion),
        "D1": d1,
        "D2": sorted(g.d2, key=lambda f: (f["where"], f["kind"])),
        "D3": g.d3,
    }


# ---------------------------------------------------------------- salida


COLUMNS = ("grupo", "arch", "func", "cc_med", "cc>=10", "mi_min", ">=5p", ">=8p",
           "clases", "coh<50", "D1", "D2", "D3_rec", "D3_imp")


def table_rows(report: dict[str, dict]) -> list[tuple]:
    rows = []
    for name, r in sorted(report.items(), key=lambda kv: (-kv[1]["functions"], kv[0])):
        pct = round(100 * r["params_ge_5"] / r["functions_lizard"]) if r["functions_lizard"] else 0
        imports = sum(f["kind"] == "import" for f in r["D3"])
        rows.append((name, r["files"], r["functions"], r["cc_mean"], r["cc_ge_10"], r["mi_min"],
                     f'{r["params_ge_5"]} ({pct} %)', r["params_ge_8"], r["classes"],
                     len(r["low_cohesion"]), len(r["D1"]), len(r["D2"]),
                     len(r["D3"]) - imports, imports))
    return rows


def print_table(report: dict[str, dict]) -> None:
    rows = [COLUMNS, *table_rows(report)]
    widths = [max(len(str(row[i])) for row in rows) for i in range(len(COLUMNS))]
    for row in rows:
        print("  ".join(str(v).ljust(w) if i == 0 else str(v).rjust(w)
                        for i, (v, w) in enumerate(zip(row, widths))))


def print_findings(report: dict[str, dict], detector: str, module: str | None) -> None:
    for name, r in sorted(report.items()):
        if module and name != module:
            continue
        items = r["low_cohesion"] if detector == "cohesion" else r[detector]
        for item in items:
            if detector == "D1":
                print(f'{name}\t{len(item["functions"])} funciones\t{", ".join(item["params"])}')
                for fn in item["functions"]:
                    print(f"\t\t{fn}")
            elif detector == "cohesion":
                print(f"{name}\t{item}")
            else:
                extra = item.get("function", item.get("branches"))
                print(f'{name}\t{item["kind"]}\t{item["where"]}\t{extra}')


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--by", choices=("axis", "package"), default="axis",
                    help="agrupar por eje de contracts/layers.toml (defecto) o por paquete")
    ap.add_argument("--json", action="store_true", help="el reporte completo en JSON")
    ap.add_argument("--findings", choices=("D1", "D2", "D3", "cohesion"),
                    help="listar los hallazgos de un detector en vez de la tabla")
    ap.add_argument("--module", help="con --findings: solo este grupo")
    args = ap.parse_args(argv)
    report = build(args.by)
    if args.json:
        json.dump(report, sys.stdout, ensure_ascii=False, indent=1, sort_keys=True)
        print()
    elif args.findings:
        print_findings(report, args.findings, args.module)
    else:
        print_table(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
