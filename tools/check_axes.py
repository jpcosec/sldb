#!/usr/bin/env python3
"""Puerta de ejes: el mapa de capacidades corresponde al código.

Las capas dicen quién puede importar a quién. Los ejes dicen qué sabe hacer el
sistema. Son dimensiones ortogonales y ambas se degradan en silencio: un mapa de
capacidades escrito a mano envejece igual que cualquier inventario.

El mapa está en `contracts/layers.toml`, sección `[[axis]]`.

Qué rechaza:

- una ruta declarada en un eje que no existe
- un archivo de `src/` que ningún eje reclama
- una dependencia externa confinada a un eje que se filtró a otro
- un eje marcado `extractable` que empezó a importar de fuera
- un archivo reclamado por dos ejes

Con `--ports`: una llamada a `subprocess` con `git` fuera de la carpeta `ports/`.

Con `--libs`: un eje del anillo `lib` que importa a otro eje `lib` sin declararlo en
su campo `libs`. Una declaración que ya no se usa solo se avisa.

Qué no ve: si la descripción de lo que un eje «sabe hacer» es buena. Eso es prosa
y queda para revisión humana.

    python tools/check_axes.py
    python tools/check_axes.py --map    # el mapa con el acoplamiento medido
"""

from __future__ import annotations

import argparse
import ast
import re
import sys
import tomllib
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src" / "sldb"
CONTRACT = ROOT / "contracts" / "layers.toml"
#: Deuda de anillos y de tamaño: solo puede encogerse (ver `debt_problems`).
DEBT = ROOT / "contracts" / "anillos_deuda.toml"

#: Anillos de adentro hacia afuera (docs/spec/mecanismos/anillos.md): los seis
#: niveles del kernel, las librerías y las caras. Cada eje es un módulo de
#: docs/spec/mecanismos/modulos.md y declara `ring`; un eje solo puede importar de
#: su anillo o de uno más interno.
RINGS = ["k0", "k1", "k2", "k3", "k4", "k5", "lib", "faces"]
#: El anillo de las librerías: entre sus ejes vale la puerta `--libs`.
LIB_RING = "lib"
PORTS_DIR = "ports/"

#: Techos de tamaño. Lo que hoy los excede está en la lista de deuda.
MAX_FUNCTION_LINES = 40
MAX_FILE_LINES = 300

#: Fuera del mapa por diseño: la interfaz es transporte y no una capacidad, los
#: ejemplos y plantillas son material, y la raíz del paquete solo reexporta.
#: Fuera del mapa por diseño: la interfaz es transporte, no una capacidad, y los
#: ejemplos y plantillas son material. Todo lo demás debe pertenecer a un eje.
UNMAPPED = {"cli", "examples", "assets", "templates"}

#: Archivos de la raíz del paquete que no son una capacidad: el punto de entrada.
UNMAPPED_FILES = {"__main__.py"}

#: Nombre del módulo de Python para cada dependencia declarada en el contrato.
MODULE = {"markdown-it-py": "markdown_it", "pydantic": "pydantic",
          "jinja2": "jinja2", "networkx": "networkx", "click": "click",
          "argparse": "argparse", "ast": "ast", "mcp": "mcp", "tree-sitter": "tree_sitter", "tree-sitter-python": "tree_sitter_python", "pyoxigraph": "pyoxigraph"}


def load() -> dict:
    return tomllib.loads(CONTRACT.read_text(encoding="utf-8"))


def _roots() -> list[Path]:
    """Piloto Polylith: `sldb` vive en tres raíces; las rutas del contrato son lógicas
    (`ports/git.py`) y se resuelven en cualquiera de las tres. Si `SRC` no está bajo
    una de esas raíces (los fixtures de test lo apuntan a un árbol mínimo), es la única."""
    if SRC.parent.name not in ("src", "components", "bases"):
        return [SRC]
    base = SRC.parent.parent
    return [base / d / SRC.name for d in ("src", "components", "bases")]


def source_files() -> list[Path]:
    return sorted(p for root in _roots() for p in root.rglob("*.py"))


def rel_of(path: Path) -> Path:
    return next(path.relative_to(r) for r in _roots() if path.is_relative_to(r))


def read_rel(rel: str) -> str:
    return next((r / rel).read_text(encoding="utf-8", errors="ignore")
                for r in _roots() if (r / rel).is_file())


def find_declared(declared: str) -> Path | None:
    return next((r / declared for r in _roots() if (r / declared).exists()), None)


def owner_map(axes: list[dict]) -> tuple[dict[str, str], set[str]]:
    """Qué eje reclama cada archivo, y qué ejes declaran una carpeta entera.

    La distinción importa: un eje que declara `links` absorbe cualquier archivo
    nuevo que alguien ponga ahí, sin que nada lo note. Un eje que declara archivos
    uno por uno obliga a decidir. Lo primero es cómodo y lo segundo es una puerta,
    así que al menos hay que saber cuáles son cómodos.
    """
    owner: dict[str, str] = {}
    wildcard: set[str] = set()
    for axis in axes:
        for declared in axis["paths"]:
            target = find_declared(declared)
            if target is None:
                continue
            if target.suffix == ".py":
                if target.is_file():
                    owner[str(rel_of(target))] = axis["id"]
                continue
            wildcard.add(axis["id"])
            for path in target.rglob("*.py"):
                if path.is_file():
                    owner[str(rel_of(path))] = axis["id"]
    return owner, wildcard


def duplicate_claims(axes: list[dict]) -> dict[str, list[str]]:
    """Archivos que las rutas de dos ejes distintos reclaman a la vez.

    `owner_map` deja ganar al último del TOML y el empate no se ve; esto lo hace
    visible. Un archivo con dos dueños no tiene anillo ni unidad claros.
    """
    claims: dict[str, list[str]] = defaultdict(list)
    for axis in axes:
        for declared in axis["paths"]:
            target = find_declared(declared)
            if target is None:
                continue
            files = [target] if target.suffix == ".py" else sorted(target.rglob("*.py"))
            for path in files:
                if path.is_file():
                    ids = claims[str(rel_of(path))]
                    if axis["id"] not in ids:
                        ids.append(axis["id"])
    return {rel: ids for rel, ids in claims.items() if len(ids) > 1}


def coupling(owner: dict[str, str]) -> dict[tuple[str, str], int]:
    """Aristas entre ejes: un import absoluto de un archivo de A a un archivo de B.

    Solo ve `from sldb.x import`: no los relativos. Las cifras de las unidades
    declaradas en el contrato están medidas así; la puerta de anillos usa
    `import_edges`, que sí los ve.
    """
    edges: dict[tuple[str, str], int] = defaultdict(int)
    for rel, axis in owner.items():
        text = read_rel(rel)
        for match in re.finditer(r"from sldb\.([\w.]+) import", text):
            base = match.group(1).replace(".", "/")
            for candidate in (f"{base}.py", f"{base}/__init__.py"):
                if (target := owner.get(candidate)) and target != axis:
                    edges[(axis, target)] += 1
                    break
    return edges


def _module_file(owner: dict[str, str], dotted: str) -> str | None:
    base = dotted.replace(".", "/")
    return next((c for c in (f"{base}.py", f"{base}/__init__.py") if c in owner), None)


def _type_checking_lines(tree: ast.AST) -> set[int]:
    """Líneas dentro de `if TYPE_CHECKING:`: no son dependencia de ejecución."""
    lines: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.If):
            test = ast.unparse(node.test)
            if test in ("TYPE_CHECKING", "typing.TYPE_CHECKING"):
                for child in node.body:
                    lines.update(range(child.lineno, (child.end_lineno or child.lineno) + 1))
    return lines


def import_edges(owner: dict[str, str]) -> list[tuple[str, str, str]]:
    """Cada import de sldb entre archivos mapeados: (archivo, módulo, archivo destino).

    Lee con `ast`, así que ve los imports relativos (`from .x import y`), los
    diferidos dentro de funciones y los `import sldb.x`; deja fuera lo que está
    bajo `TYPE_CHECKING`. `from pkg import sub` cuenta como el módulo `pkg.sub`
    cuando ese archivo existe.
    """
    out: list[tuple[str, str, str]] = []
    for rel in sorted(owner):
        tree = ast.parse(read_rel(rel))
        skip = _type_checking_lines(tree)
        pkg = rel.split("/")[:-1]
        for node in ast.walk(tree):
            if getattr(node, "lineno", None) in skip:
                continue
            targets: list[str] = []
            if isinstance(node, ast.ImportFrom):
                if node.level:
                    base = pkg[: len(pkg) - (node.level - 1)] if node.level > 1 else pkg
                    mod = ".".join(base + ([node.module] if node.module else []))
                elif node.module and (node.module == "sldb" or node.module.startswith("sldb.")):
                    mod = node.module[len("sldb."):] if node.module != "sldb" else ""
                else:
                    continue
                for alias in node.names:
                    sub = f"{mod}.{alias.name}" if mod else alias.name
                    targets.append(sub if _module_file(owner, sub) else mod)
            elif isinstance(node, ast.Import):
                targets = [a.name[len("sldb."):] for a in node.names if a.name.startswith("sldb.")]
            for mod in targets:
                if mod and (dest := _module_file(owner, mod)) and dest != rel:
                    out.append((rel, mod, dest))
    return sorted(set(out))


def ring_violations(axes: list[dict], owner: dict[str, str]) -> set[tuple[str, str]]:
    """Imports de un eje a otro de un anillo MÁS EXTERNO: (archivo, módulo)."""
    rank = {a["id"]: RINGS.index(a["ring"]) for a in axes}
    return {(rel, mod) for rel, mod, dest in import_edges(owner)
            if rank[owner[dest]] > rank[owner[rel]]}


def size_offenders(rels: list[str]) -> dict[str, int]:
    """Archivos y funciones sobre el techo: clave `archivo` o `archivo::calificado`."""
    found: dict[str, int] = {}
    for rel in rels:
        text = read_rel(rel)
        if (n := len(text.splitlines())) > MAX_FILE_LINES:
            found[rel] = n
        stack: list[str] = []

        def visit(node: ast.AST) -> None:
            for child in ast.iter_child_nodes(node):
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    stack.append(child.name)
                    if not isinstance(child, ast.ClassDef):
                        size = child.end_lineno - child.lineno + 1
                        if size > MAX_FUNCTION_LINES:
                            found[f"{rel}::{'.'.join(stack)}"] = size
                    visit(child)
                    stack.pop()
                else:
                    visit(child)

        visit(ast.parse(text))
    return found


def debt_problems(found: dict[str, int], declared: dict[str, int], what: str) -> list[str]:
    """La deuda solo puede encogerse: ni nuevas, ni vencidas, ni crecidas."""
    problems = []
    for key in sorted(found.keys() - declared.keys()):
        problems.append(f"{what} nuevo, fuera de la lista de deuda: {key}"
                        + (f" ({found[key]})" if found[key] else ""))
    for key in sorted(declared.keys() - found.keys()):
        problems.append(f"{what} vencido en la lista de deuda (ya no existe): {key} — "
                        f"sácalo de contracts/anillos_deuda.toml")
    for key in sorted(found.keys() & declared.keys()):
        if found[key] > declared[key]:
            problems.append(f"{what} creció: {key} tenía {declared[key]} y ahora {found[key]}")
        elif found[key] < declared[key]:
            problems.append(f"{what} encogió: {key} {declared[key]} → {found[key]}; "
                            f"baja la cifra en contracts/anillos_deuda.toml")
    return problems


#: Funciones de `subprocess` que lanzan un proceso.
_SPAWN = {"run", "Popen", "call", "check_call", "check_output"}


def _starts_with_git(node: ast.expr) -> bool:
    """El comando es una lista o un texto cuyo primer elemento es `git`."""
    if isinstance(node, (ast.List, ast.Tuple)):
        return bool(node.elts) and _starts_with_git(node.elts[0])
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value.split(" ", 1)[0] == "git"
    return False


def git_calls(rels: list[str]) -> dict[str, int]:
    """Llamadas a `subprocess` cuyo comando empieza con `git`, por archivo (con `ast`)."""
    found: dict[str, int] = {}
    for rel in rels:
        tree = ast.parse(read_rel(rel))
        bare = {a.asname or a.name for n in ast.walk(tree)
                if isinstance(n, ast.ImportFrom) and n.module == "subprocess" for a in n.names}
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call) or not node.args:
                continue
            func = node.func
            spawn = ((isinstance(func, ast.Attribute) and func.attr in _SPAWN
                      and isinstance(func.value, ast.Name) and func.value.id == "subprocess")
                     or (isinstance(func, ast.Name) and func.id in bare and func.id in _SPAWN))
            if spawn and _starts_with_git(node.args[0]):
                found[rel] = found.get(rel, 0) + 1
    return found


def ports_problems(owner: dict[str, str], debt: dict[str, dict[str, int]]) -> list[str]:
    """`git` solo se corre desde `ports/`; lo que queda fuera, contra la lista de deuda.

    Se mira la carpeta y no el eje: el eje `puertos` puede crecer con otras interfaces hacia
    afuera, y eso no les da permiso para correr git.
    """
    rels = sorted(str(r) for p in source_files() if not str(r := rel_of(p)).startswith(PORTS_DIR))
    return debt_problems(git_calls(rels), debt["git"], "llamada a git fuera de los puertos")


def load_debt(path: Path = DEBT) -> dict[str, dict[str, int]]:
    raw = tomllib.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    return {
        "import": {f"{e['file']} -> {e['module']}": 0 for e in raw.get("import", [])},
        "size": {e["key"]: e["lines"] for e in raw.get("size", [])},
        "git": {e["file"]: e["calls"] for e in raw.get("git", [])},
    }


def anillos_problems(axes: list[dict], owner: dict[str, str],
                     debt: dict[str, dict[str, int]]) -> list[str]:
    """Imports hacia un anillo externo, contra la lista de deuda."""
    problems = []
    for axis in axes:
        if axis.get("ring") not in RINGS:
            problems.append(f"el eje `{axis['id']}` no declara `ring` válido {RINGS}")
    if problems:
        return problems
    found = {f"{f} -> {m}": 0 for f, m in ring_violations(axes, owner)}
    return debt_problems(found, debt["import"], "import hacia un anillo externo")


def size_problems(owner: dict[str, str], debt: dict[str, dict[str, int]]) -> list[str]:
    """Funciones y archivos sobre el techo, contra la lista de deuda."""
    return debt_problems(size_offenders(sorted(owner)), debt["size"], "tamaño sobre el techo")


def lib_pairs(axes: list[dict], owner: dict[str, str]) -> dict[tuple[str, str], int]:
    """Imports entre ejes distintos del anillo `lib`: (origen, destino) -> cuántos.

    Cuenta igual que la puerta de anillos (`import_edges`): un import es un archivo
    que nombra un módulo de Python de otro eje.
    """
    libs = {a["id"] for a in axes if a.get("ring") == LIB_RING}
    pairs: dict[tuple[str, str], int] = defaultdict(int)
    for rel, _mod, dest in import_edges(owner):
        a, b = owner[rel], owner[dest]
        if a != b and a in libs and b in libs:
            pairs[(a, b)] += 1
    return dict(pairs)


def libs_problems(axes: list[dict], owner: dict[str, str]) -> tuple[list[str], list[str]]:
    """Una librería importa a otra solo si lo declara en `libs`: (errores, avisos).

    Error: un par que existe en el código y no está declarado, o una declaración que
    no nombra un eje del anillo `lib`. Aviso: un par declarado que ya nadie usa.
    """
    libs = {a["id"] for a in axes if a.get("ring") == LIB_RING}
    problems: list[str] = []
    declared: set[tuple[str, str]] = set()
    for axis in axes:
        for other in axis.get("libs") or []:
            if axis["id"] not in libs:
                problems.append(f"el eje `{axis['id']}` declara `libs` y no es del anillo `{LIB_RING}`")
            elif other not in libs or other == axis["id"]:
                problems.append(f"el eje `{axis['id']}` declara en `libs` a `{other}`, "
                                f"que no es otro eje del anillo `{LIB_RING}`")
            else:
                declared.add((axis["id"], other))
    found = lib_pairs(axes, owner)
    for a, b in sorted(found.keys() - declared):
        problems.append(f"import entre librerías sin declarar: `{a}` importa a `{b}` "
                        f"({found[(a, b)]}) — córtalo o decláralo en `libs` del eje `{a}`")
    warnings = [f"`{a}` declara en `libs` a `{b}` y ya no lo importa — "
                f"sácalo de contracts/layers.toml" for a, b in sorted(declared - found.keys())]
    return problems, warnings


def write_debt(axes: list[dict], owner: dict[str, str]) -> None:
    """Escribe la deuda de hoy. Solo para fijar el punto de partida: después se edita a mano hacia abajo."""
    lines = ["# Deuda de anillos y de tamaño. Solo puede encogerse: `tools/check_axes.py`",
             "# rechaza una entrada que ya no existe, una que creció y cualquiera nueva.",
             "# `[[git]]` cuenta las llamadas a git fuera de `ports/` (lo ideal es que siga vacía).",
             "# Regenerar todo con `--write-debt` borraría el trabajo hecho: no se hace. Se hizo una",
             "# sola vez, el 2026-11-28, cuando los ejes pasaron a ser módulos y los anillos los del",
             "# kernel (docs/spec/mecanismos/deuda-por-modulo.md): con la vara anterior eran 125 imports.", ""]
    for f, m in sorted(ring_violations(axes, owner)):
        lines += ["[[import]]", f'file = "{f}"', f'module = "{m}"', ""]
    for key, n in sorted(size_offenders(sorted(owner)).items()):
        lines += ["[[size]]", f'key = "{key}"', f"lines = {n}", ""]
    outside = sorted(str(r) for p in source_files() if not str(r := rel_of(p)).startswith(PORTS_DIR))
    for rel, n in sorted(git_calls(outside).items()):
        lines += ["[[git]]", f'file = "{rel}"', f"calls = {n}", ""]
    DEBT.write_text("\n".join(lines), encoding="utf-8")


def print_units(contract: dict, sizes: dict[str, int]) -> None:
    """Las unidades viables declaradas, y la función que le falta a cada una.

    Los niveles del DAG no son las unidades, y confundirlos es el error natural
    al leer el grafo: un nivel responde «¿quién importa a quién?» y una unidad
    «¿qué se sostiene solo?».
    """
    units = contract.get("unit", [])
    if not units:
        print("  el contrato no declara unidades")
        return

    gaps: dict[str, list[str]] = {}
    for gap in contract.get("unit_gap", []):
        for unit in gap["missing_in"]:
            gaps.setdefault(unit, []).append(gap["function"])

    print("  unidad                 ejes  arch.  necesita  la necesitan  le falta")
    for unit in units:
        total = sum(sizes.get(a, 0) for a in unit["axes"])
        mark = "·extraíble" if unit.get("extractable_today") else ""
        print(f"  {unit['id']:22} {len(unit['axes']):3} {total:6} "
              f"{unit['needs']:9} {unit['needed_by']:13}  "
              f"{', '.join(gaps.get(unit['id'], [])) or '—'} {mark}")

    for other in contract.get("non_unit", []):
        total = sum(sizes.get(a, 0) for a in other["axes"])
        print(f"\n  NO es unidad: {other['id']} ({total} archivos) — "
              f"{other['verdict']}")
        print(f"    necesita {other['needs']}, lo necesitan {other['needed_by']}")


def print_dag(axes: list[dict], owner: dict[str, str], sizes: dict[str, int]) -> None:
    """El orden de dependencia entre ejes, y los nudos que lo impiden.

    El grafo de ejes **no** es acíclico. Un dibujo por niveles es verdadero y
    engañoso a la vez: el orden existe, pero esconde que algunos de sus nodos son
    grupos de ejes mutuamente dependientes. Esto imprime las dos cosas.
    """
    import networkx as nx

    edges = coupling(owner)
    graph = nx.DiGraph([(a, b, {"weight": n}) for (a, b), n in edges.items()])
    graph.add_nodes_from(a["id"] for a in axes)

    acyclic = nx.is_directed_acyclic_graph(graph)
    print(f"  es DAG: {'sí' if acyclic else 'NO'}")
    if not acyclic:
        print(f"  {len(list(nx.simple_cycles(graph)))} ciclos entre ejes")

    groups = list(nx.strongly_connected_components(graph))
    knots = sorted((g for g in groups if len(g) > 1), key=len, reverse=True)

    condensed = nx.condensation(graph, groups)
    level: dict[int, int] = {}
    for node in nx.topological_sort(condensed):
        level[node] = max((level[p] for p in condensed.predecessors(node)),
                          default=-1) + 1

    print("\n  niveles (0 = no depende de nadie):")
    for node in sorted(level, key=lambda n: -level[n]):
        members = sorted(condensed.nodes[node]["members"])
        total = sum(sizes[m] for m in members)
        label = (f"nudo de {len(members)}: {', '.join(members)}"
                 if len(members) > 1 else members[0])
        print(f"    nivel {level[node]}  {label}  ({total} archivos)")

    for knot in knots:
        inner = sorted(((a, b, n) for (a, b), n in edges.items()
                        if a in knot and b in knot), key=lambda x: -x[2])
        weak = [e for e in inner if e[2] <= 2]
        print(f"\n  nudo de {len(knot)} ejes — {len(inner)} aristas internas, "
              f"{len(weak)} de peso ≤2:")
        for a, b, n in weak:
            print(f"    {a:20} → {b:20} {n}")

    print("\n  cuánto se desarma al ignorar las aristas débiles:")
    for threshold in (1, 2, 3, 5, 8):
        pruned = nx.DiGraph([(a, b) for (a, b), n in edges.items() if n > threshold])
        pruned.add_nodes_from(a["id"] for a in axes)
        left = [g for g in nx.strongly_connected_components(pruned) if len(g) > 1]
        verdict = ("DAG" if not left else
                   f"{len(left)} nudos, el mayor de {max(len(g) for g in left)}")
        print(f"    peso ≤{threshold}: {verdict}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--map", action="store_true", help="imprime el mapa y sale")
    modes.add_argument("--dag", action="store_true",
                        help="niveles, nudos y las aristas que los cierran")
    modes.add_argument("--rings", action="store_true",
                        help="solo la puerta de anillos: imports hacia un anillo externo")
    modes.add_argument("--size", action="store_true",
                        help="solo la puerta de tamaño: funciones y archivos sobre el techo")
    modes.add_argument("--ports", action="store_true",
                       help="solo la puerta de puertos: git se corre solo desde `ports/`")
    modes.add_argument("--libs", action="store_true",
                       help="solo la puerta de librerías: una librería importa a otra solo si lo declara")
    modes.add_argument("--write-debt", action="store_true",
                        help="escribe la deuda actual en contracts/anillos_deuda.toml")
    modes.add_argument("--units", action="store_true",
                        help="las unidades viables y qué función les falta")
    args = parser.parse_args()

    contract = load()
    axes = contract.get("axis", [])
    if not axes:
        sys.exit("el contrato no declara ejes")

    owner, wildcard = owner_map(axes)
    sizes: dict[str, int] = defaultdict(int)
    for axis in owner.values():
        sizes[axis] += 1

    if args.write_debt:
        write_debt(axes, owner)
        return 0

    if args.rings or args.size or args.ports:
        debt = load_debt()
        name, key, check = (("anillos", "import", anillos_problems) if args.rings
                            else ("tamaño", "size", size_problems) if args.size
                            else ("puertos", "git", ports_problems))
        found = check(axes, owner, debt) if args.rings else check(owner, debt)
        for problem in found:
            print(f"  ERROR  {problem}")
        print(f"  deuda  {len(debt[key])} entradas; solo pueden salir")
        print(f"{'FAIL' if found else 'PASS'}: {name} — {len(found)} violaciones")
        return 1 if found else 0

    if args.libs:
        found, warnings = libs_problems(axes, owner)
        for problem in found:
            print(f"  ERROR  {problem}")
        for warning in warnings:
            print(f"  aviso  {warning}")
        pairs = lib_pairs(axes, owner)
        print(f"  nota   {sum(pairs.values())} imports en {len(pairs)} pares entre librerías")
        print(f"{'FAIL' if found else 'PASS'}: librerías — {len(found)} violaciones, "
              f"{len(warnings)} avisos")
        return 1 if found else 0

    if args.map:
        print("  eje                    anillo  archivos  externo")
        for axis in axes:
            print(f"  {axis['id']:22} {axis.get('ring', '?'):6} {sizes[axis['id']]:5}     "
                  f"{', '.join(axis.get('external') or []) or '—'}")
        print("\n  acoplamiento entre ejes:")
        for (a, b), n in sorted(coupling(owner).items(), key=lambda x: -x[1]):
            print(f"    {a:20} → {b:20} {n}")
        return 0

    if args.dag:
        print_dag(axes, owner, sizes)
        return 0

    if args.units:
        print_units(contract, sizes)
        return 0

    problems: list[str] = []

    # Una ruta declarada y ausente: el mapa habla de algo que ya no existe.
    for axis in axes:
        for declared in axis["paths"]:
            if find_declared(declared) is None:
                problems.append(
                    f"el eje `{axis['id']}` declara `{declared}` y no existe")

    # Un archivo reclamado por dos ejes: el último del TOML gana y nadie se entera.
    for rel, ids in sorted(duplicate_claims(axes).items()):
        problems.append(f"archivo en dos ejes: {rel} — lo reclaman `{'`, `'.join(ids)}`; "
                        f"deja solo uno")

    # Un archivo que ningún eje reclama: una capacidad nueva sin declarar, o un
    # archivo que cambió de sitio sin que el mapa lo siguiera.
    for path in source_files():
        rel = rel_of(path)
        if (rel.parts[0] in UNMAPPED or rel.name == "__init__.py"
                or str(rel) in UNMAPPED_FILES):
            continue
        if str(rel) not in owner:
            problems.append(f"archivo sin eje: {rel} — decide a qué capacidad pertenece")

    # Una dependencia externa confinada a un eje es la prueba de que el eje tiene
    # frontera. Si se filtra a otro, la frontera se rompió.
    # Una dependencia puede estar declarada en varios ejes — `networkx` lo está en
    # dos. Lo que se verifica es que no aparezca en NINGUNO de los demás, no que
    # viva en uno solo. La primera versión salía del bucle cuando había más de un
    # declarante, y entonces las dos dependencias más importantes del sistema
    # quedaban sin vigilar.
    pervasive = set(contract.get("axis_external", {}).get("pervasive", []))
    confined = defaultdict(set)
    for axis in axes:
        for dep in axis.get("external") or []:
            confined[dep].add(axis["id"])
    for dep, owners in sorted(confined.items()):
        if dep not in MODULE or dep in pervasive:
            continue
        module = MODULE[dep]
        pattern = re.compile(rf"^\s*(?:import {module}|from {module}[\s.])", re.M)
        for rel, axis in sorted(owner.items()):
            if axis in owners:
                continue
            if pattern.search(read_rel(rel)):
                problems.append(
                    f"{rel}: el eje `{axis}` usa `{dep}`, declarada de "
                    f"`{', '.join(sorted(owners))}`")

    # Un eje extraíble que empieza a importar de fuera deja de serlo, y esa es
    # justamente la propiedad por la que se lo marcó.
    for axis in axes:
        if not axis.get("extractable"):
            continue
        inside = {r for r, a in owner.items() if a == axis["id"]}
        for rel in sorted(inside):
            text = read_rel(rel)
            for match in re.finditer(r"from sldb\.([\w.]+) import", text):
                base = match.group(1).replace(".", "/")
                hit = next((owner.get(c) for c in (f"{base}.py", f"{base}/__init__.py")
                            if owner.get(c)), None)
                if hit and hit != axis["id"]:
                    problems.append(
                        f"{rel}: el eje `{axis['id']}` está marcado extraíble y "
                        f"ahora importa de `{hit}`")

    # Las unidades declaradas tienen que cubrir todos los ejes, y sus cifras de
    # acoplamiento tienen que corresponder al código. Un contrato de unidades que
    # envejece es peor que no tenerlo: afirma que algo se sostiene solo.
    units = contract.get("unit", []) + contract.get("non_unit", [])
    if units:
        declared = {a for u in units for a in u["axes"]}
        known = {a["id"] for a in axes}
        for extra in sorted(declared - known):
            problems.append(f"una unidad declara el eje `{extra}`, que no existe")
        for orphan in sorted(known - declared):
            problems.append(
                f"el eje `{orphan}` no pertenece a ninguna unidad — "
                f"decide si se sostiene solo o dentro de cuál")

        edges = coupling(owner)
        for unit in units:
            members = set(unit["axes"])
            needs = sum(1 for (a, b) in edges if a in members and b not in members)
            needed = sum(1 for (a, b) in edges if b in members and a not in members)
            if needs != unit["needs"] or needed != unit["needed_by"]:
                problems.append(
                    f"la unidad `{unit['id']}` declara necesitar {unit['needs']} "
                    f"y ser necesitada por {unit['needed_by']}; el código dice "
                    f"{needs} y {needed}")

    for problem in problems:
        print(f"  ERROR  {problem}")

    if units:
        viable = contract.get("unit", [])
        ready = [u["id"] for u in viable if u.get("extractable_today")]
        print(f"  nota   {len(viable)} unidades viables, {len(ready)} extraíbles hoy: "
              f"{', '.join(ready)}")
        for gap in contract.get("unit_gap", []):
            print(f"  deuda  función `{gap['function']}` ausente en "
                  f"{len(gap['missing_in'])} de {len(viable)} unidades")

    debt = contract.get("axis_debt", [])
    print(f"  nota   {len(wildcard)} de {len(axes)} ejes declaran carpetas enteras "
          f"y absorben archivos nuevos sin avisar")
    if debt:
        print(f"  deuda  {len(debt)} deudas de eje declaradas: "
              f"{', '.join(d['id'] for d in debt)}")
    print(f"{'FAIL' if problems else 'PASS'}: ejes — {len(axes)} declarados, "
          f"{len(owner)} archivos mapeados, {len(problems)} violaciones")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
