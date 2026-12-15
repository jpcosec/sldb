"""El socket del residente de Kimun: dónde vive, qué binario lo levanta y cómo se le habla."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import socket
from pathlib import Path
from typing import Any, Mapping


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


def _chunk_before_newline(chunk: bytes) -> tuple[bytes, bool]:
    """El pedazo de `chunk` hasta el primer salto de línea, y si ahí termina la respuesta."""
    nl = chunk.find(b"\n")
    return (chunk[:nl], True) if nl != -1 else (chunk, False)


def _read_response_line(conn: socket.socket) -> bytes:
    """La primera línea que el residente responde, juntando los pedazos que lleguen."""
    chunks: list[bytes] = []
    while True:
        chunk = conn.recv(65536)
        if not chunk:
            break
        piece, done = _chunk_before_newline(chunk)
        chunks.append(piece)
        if done:
            break
    return b"".join(chunks)


def send_request(sock_path: str | os.PathLike[str], payload: Mapping[str, Any], *, timeout: float = 30.0) -> dict[str, Any] | None:
    """Send one JSON request line over AF_UNIX `sock_path` and parse the JSON response."""
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as conn:
        conn.settimeout(timeout)
        conn.connect(os.fspath(sock_path))
        conn.sendall((json.dumps(payload, separators=(",", ":")) + "\n").encode("utf-8"))
        raw = _read_response_line(conn).decode("utf-8").strip()
        return json.loads(raw) if raw else None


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
