"""El socket del residente de Kimun: dónde vive, qué binario lo levanta y cómo se le habla."""

from __future__ import annotations

import codecs
import hashlib
import json
import os
import shutil
import socket
from pathlib import Path
from typing import Any, BinaryIO, Mapping


def _local_kimun_bin() -> str | None:
    """El launcher de Kimun en `~/.local/bin` o en el repo conocido, si existe tal cual."""
    local = Path.home() / ".local" / "bin" / "kimun"
    if local.is_file():
        return str(local)
    repo_bin = Path("/home/jp/proyectos/kimun/bin/kimun")
    return str(repo_bin) if repo_bin.is_file() else None


def default_kimun_bin(env: Mapping[str, str]) -> str:
    """Resolve the `kimun` launcher executable from `env`, `PATH`, or `~/.local/bin/kimun`."""
    if explicit := env.get("KIMUN_BIN"):
        return explicit
    if found := shutil.which("kimun", path=env.get("PATH")):
        return found
    return _local_kimun_bin() or "kimun"


def _run_dir(env_map: Mapping[str, str], digest16: str) -> Path:
    """El directorio del residente: el primero de `KIMUN_RESIDENT_DIR`, `XDG_RUNTIME_DIR`, `TMPDIR` que haya."""
    base = env_map.get("KIMUN_RESIDENT_DIR") or env_map.get("XDG_RUNTIME_DIR") or env_map.get("TMPDIR") or "/tmp"
    return Path(base) / "kimun-resident" / digest16


def runtime_paths(root: str | os.PathLike[str], env: Mapping[str, str] | None = None) -> dict[str, Path]:
    """Return `{dir, socket, lock, meta}` matching `kimun.face.cli.client/runtime-paths`."""
    env_map = os.environ if env is None else env
    real_root = os.path.realpath(os.path.abspath(os.fspath(root) or "."))
    digest16 = hashlib.sha256(real_root.encode("utf-8")).hexdigest()[:16]
    run_dir = _run_dir(env_map, digest16)
    return {"dir": run_dir, "socket": run_dir / "s", "lock": run_dir / "lock", "meta": run_dir / "meta.edn"}


def _utf16_units(text: str) -> int:
    """How long the JVM counts `text`: one unit per character, two outside the basic plane."""
    return len(text) + sum(ch > "\uffff" for ch in text)


def _read_output(stream: BinaryIO, units: int) -> str:
    """The raw output that follows the head: `units` characters as the JVM counts them."""
    decoder, parts, pending = codecs.getincrementaldecoder("utf-8")(), [], units
    while pending > 0:
        chunk = stream.read1(65536)
        if not chunk:
            raise RuntimeError(f"kimun resident closed with {pending} of {units} output characters unread")
        parts.append(decoder.decode(chunk))
        pending -= _utf16_units(parts[-1])
    return "".join(parts)


def _read_response(stream: BinaryIO) -> dict[str, Any] | None:
    """The response: one JSON line which, when it carries `output-chars`, is only the head and
    the output comes raw after it. An older resident sends the output inside the line."""
    raw = stream.readline().decode("utf-8").strip()
    head = json.loads(raw) if raw else None
    if isinstance(head, dict) and (units := head.pop("output-chars", None)) is not None:
        head["output"] = _read_output(stream, int(units))
    return head


def send_request(sock_path: str | os.PathLike[str], payload: Mapping[str, Any], *, timeout: float = 30.0) -> dict[str, Any] | None:
    """Send one JSON request line over AF_UNIX `sock_path` and read the response, output included."""
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as conn:
        conn.settimeout(timeout)
        conn.connect(os.fspath(sock_path))
        conn.sendall((json.dumps(payload, separators=(",", ":")) + "\n").encode("utf-8"))
        with conn.makefile("rb") as stream:
            return _read_response(stream)


def parse_envelope(output: str) -> dict[str, Any] | None:
    """El envelope JSON de una salida que empieza con `{`, o None si no lo trae o no parsea."""
    stripped = output.lstrip()
    if not stripped.startswith("{"):
        return None
    try:
        envelope = json.loads(stripped)
    except json.JSONDecodeError:
        return None
    return envelope if isinstance(envelope, dict) else None
