"""Layer -1 port: thin Python client for the per-project `kimun` resident daemon.

Mirrors the exact runtime path derivation and single-line JSON Unix-domain socket
protocol implemented by `kimun.face.cli.client` and `kimun.face.cli.resident`.
No dependencies outside Python's standard library.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import socket
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence

DEFAULT_IDLE_MS = 300_000


def _default_kimun_bin(env: Mapping[str, str]) -> str:
    """Resolve the `kimun` launcher executable from `env`, `PATH`, or `~/.local/bin/kimun`."""
    explicit = env.get("KIMUN_BIN")
    if explicit:
        return explicit
    found = shutil.which("kimun", path=env.get("PATH"))
    if found:
        return found
    local = Path.home() / ".local" / "bin" / "kimun"
    if local.is_file():
        return str(local)
    repo_bin = Path("/home/jp/proyectos/kimun/bin/kimun")
    if repo_bin.is_file():
        return str(repo_bin)
    return "kimun"


def runtime_paths(root: str | os.PathLike[str], env: Mapping[str, str] | None = None) -> dict[str, Path]:
    """Return `{dir, socket, lock, meta}` matching `kimun.face.cli.client/runtime-paths`."""
    env_map = os.environ if env is None else env
    real_root = os.path.realpath(os.path.abspath(os.fspath(root) or "."))
    digest16 = hashlib.sha256(real_root.encode("utf-8")).hexdigest()[:16]
    base = (
        env_map.get("KIMUN_RESIDENT_DIR")
        or env_map.get("XDG_RUNTIME_DIR")
        or env_map.get("TMPDIR")
        or "/tmp"
    )
    run_dir = Path(base) / "kimun-resident" / digest16
    return {
        "dir": run_dir,
        "socket": run_dir / "s",
        "lock": run_dir / "lock",
        "meta": run_dir / "meta.edn",
    }


def send_request(
    sock_path: str | os.PathLike[str],
    payload: Mapping[str, Any],
    *,
    timeout: float = 30.0,
) -> dict[str, Any] | None:
    """Send one JSON request line over AF_UNIX `sock_path` and parse the JSON response."""
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as conn:
        conn.settimeout(timeout)
        conn.connect(os.fspath(sock_path))
        conn.sendall((json.dumps(payload, separators=(",", ":")) + "\n").encode("utf-8"))
        chunks: list[bytes] = []
        while True:
            chunk = conn.recv(65536)
            if not chunk:
                break
            nl = chunk.find(b"\n")
            if nl != -1:
                chunks.append(chunk[:nl])
                break
            chunks.append(chunk)
        raw = b"".join(chunks).decode("utf-8").strip()
        if not raw:
            return None
        return json.loads(raw)


@dataclass(frozen=True)
class ResidentResult:
    """Normalized result of forwarding a CLI command to a `kimun` resident."""

    exit_code: int
    output: str
    err: str | None
    envelope: dict[str, Any] | None
    elapsed_ms: float

    @property
    def ok(self) -> bool:
        return self.exit_code == 0 and (self.envelope is None or bool(self.envelope.get("ok", True)))

    @property
    def data(self) -> Any:
        if isinstance(self.envelope, dict):
            return self.envelope.get("data")
        return None


class KimunResidentClient:
    """Per-project client talking to `kimun.face.cli.resident` over Unix domain sockets."""

    def __init__(
        self,
        root: str | os.PathLike[str],
        *,
        kimun_bin: str | os.PathLike[str] | None = None,
        env: Mapping[str, str] | None = None,
        idle_ms: int = DEFAULT_IDLE_MS,
    ) -> None:
        self.root = os.path.realpath(os.path.abspath(os.fspath(root) or "."))
        merged_env = dict(os.environ)
        if env:
            merged_env.update(env)
        self.env = merged_env
        self.kimun_bin = os.fspath(kimun_bin) if kimun_bin else _default_kimun_bin(merged_env)
        self.idle_ms = int(idle_ms)
        self.paths = runtime_paths(self.root, merged_env)

    @property
    def socket_path(self) -> Path:
        return self.paths["socket"]

    def ping(self, *, timeout: float = 1.0) -> dict[str, Any] | None:
        """Return parsed `{ok, pid}` if resident is alive on its socket, else None."""
        try:
            resp = send_request(self.socket_path, {"op": "ping"}, timeout=timeout)
            if isinstance(resp, dict) and resp.get("ok") is True:
                return resp
        except OSError:
            return None
        return None

    def status(self, *, timeout: float = 2.0) -> dict[str, Any] | None:
        """Query live status metadata from the running resident, or None if stopped."""
        try:
            return send_request(self.socket_path, {"op": "status"}, timeout=timeout)
        except OSError:
            return None

    def ensure_running(self, *, timeout: float = 15.0) -> bool:
        """Ensure the per-project resident is running, spawning it detached if needed."""
        if self.ping() is not None:
            return True
        self.paths["dir"].mkdir(parents=True, exist_ok=True)
        cmd = [
            self.kimun_bin,
            "resident",
            "start",
            "--root",
            self.root,
            "--socket",
            str(self.paths["socket"]),
            "--lock",
            str(self.paths["lock"]),
            "--idle-ms",
            str(self.idle_ms),
        ]
        proc = subprocess.Popen(
            cmd,
            cwd=self.root,
            env=self.env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            close_fds=True,
            start_new_session=True,
        )
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if self.ping() is not None:
                return True
            if proc.poll() is not None:
                # Another caller might have won the lock cleanly; check ping once more.
                return self.ping() is not None
            time.sleep(0.025)
        return self.ping() is not None

    def stop(self, *, timeout: float = 5.0) -> bool:
        """Stop the resident cleanly and wait briefly for its socket to close."""
        try:
            resp = send_request(self.socket_path, {"op": "stop"}, timeout=timeout)
            stopped = bool(resp and resp.get("stopped"))
        except OSError:
            return False
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if self.ping(timeout=0.3) is None:
                return stopped
            time.sleep(0.02)
        return stopped

    def run(
        self,
        argv: Sequence[str],
        *,
        cwd: str | os.PathLike[str] | None = None,
        timeout: float = 60.0,
    ) -> ResidentResult:
        """Execute `argv` on the resident over Unix socket (auto-spawning on demand)."""
        if not self.ensure_running(timeout=min(timeout, 15.0)):
            raise RuntimeError(f"failed to start kimun resident for {self.root} using {self.kimun_bin}")
        t0 = time.perf_counter()
        resp = send_request(
            self.socket_path,
            {
                "op": "run",
                "argv": [str(a) for a in argv],
                "env": self.env,
                "cwd": os.path.realpath(os.path.abspath(os.fspath(cwd))) if cwd else self.root,
            },
            timeout=timeout,
        )
        dt_ms = (time.perf_counter() - t0) * 1000.0
        if not isinstance(resp, dict) or "exit" not in resp:
            raise RuntimeError(f"invalid response from kimun resident: {resp!r}")
        output = str(resp.get("output") or "")
        envelope: dict[str, Any] | None = None
        stripped = output.lstrip()
        if stripped.startswith("{"):
            try:
                envelope = json.loads(stripped)
            except json.JSONDecodeError:
                envelope = None
        return ResidentResult(
            exit_code=int(resp["exit"]),
            output=output,
            err=resp.get("err"),
            envelope=envelope,
            elapsed_ms=dt_ms,
        )

    def eval_expr(
        self,
        code: str,
        *,
        memory: bool = False,
        read_only: bool = False,
        timeout: float = 60.0,
    ) -> Any:
        """Evaluate an S-expression against the resident session and return `:value`."""
        argv = ["eval"]
        if memory:
            argv.append("--memory")
        if read_only:
            argv.append("--read-only")
        argv.extend(["--", code])
        res = self.run(argv, timeout=timeout)
        if not res.ok:
            raise RuntimeError(f"kimun eval failed ({res.exit_code}): {res.output or res.err}")
        data = res.data
        return data.get("value") if isinstance(data, dict) else data

    def declare_read(self, *, declared_only: bool = False, timeout: float = 60.0) -> dict[str, Any]:
        """Run `declare read --format json` on the warm resident."""
        argv = ["declare", "read", "--format", "json"]
        if declared_only:
            argv.append("--declared-only")
        res = self.run(argv, timeout=timeout)
        if not res.ok or not isinstance(res.data, dict):
            raise RuntimeError(f"kimun declare read failed ({res.exit_code}): {res.output or res.err}")
        return res.data

    def pkg_check(self, *, timeout: float = 60.0) -> dict[str, Any]:
        """Run `pkg check` on the resident and return its envelope data."""
        res = self.run(["pkg", "check"], timeout=timeout)
        if not res.ok or not isinstance(res.data, dict):
            raise RuntimeError(f"kimun pkg check failed ({res.exit_code}): {res.output or res.err}")
        return res.data

    def doctor(self, *, compact: bool = False, strict: bool = False, timeout: float = 60.0) -> ResidentResult:
        """Run `doctor [--compact] [--strict]` on the resident."""
        argv = ["doctor"]
        if compact:
            argv.append("--compact")
        if strict:
            argv.append("--strict")
        return self.run(argv, timeout=timeout)
