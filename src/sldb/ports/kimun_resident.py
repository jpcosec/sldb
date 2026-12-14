"""Layer -1 port: thin Python client for the per-project `kimun` resident daemon.

Mirrors the exact runtime path derivation and single-line JSON Unix-domain socket
protocol implemented by `kimun.face.cli.client` and `kimun.face.cli.resident`.
No dependencies outside Python's standard library.
"""

from __future__ import annotations

import os
import time
from pathlib import Path
from typing import Any, Mapping, Sequence

from sldb.ports.kimun_socket import default_kimun_bin, parse_envelope, runtime_paths, send_request
from sldb.ports.kimun_resident_commands import KimunResidentCommands
from sldb.ports.kimun_resident_lifecycle import KimunResidentLifecycle
from sldb.ports.resident_result import ResidentResult

__all__ = ["DEFAULT_IDLE_MS", "KimunResidentClient", "ResidentResult", "runtime_paths", "send_request"]

DEFAULT_IDLE_MS = 300_000


class KimunResidentClient(KimunResidentLifecycle, KimunResidentCommands):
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
        self.kimun_bin = os.fspath(kimun_bin) if kimun_bin else default_kimun_bin(merged_env)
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

    def _send_run(self, argv: Sequence[str], cwd: str | os.PathLike[str] | None, timeout: float) -> dict[str, Any] | None:
        """La respuesta cruda de correr `argv` en el residente."""
        payload = {"op": "run", "argv": [str(a) for a in argv], "env": self.env,
                   "cwd": os.path.realpath(os.path.abspath(os.fspath(cwd))) if cwd else self.root}
        return send_request(self.socket_path, payload, timeout=timeout)

    def _result_from(self, resp: Any, elapsed_ms: float) -> ResidentResult:
        """El `ResidentResult` de una respuesta del residente; RuntimeError si no trae `exit`."""
        if not isinstance(resp, dict) or "exit" not in resp:
            raise RuntimeError(f"invalid response from kimun resident: {resp!r}")
        output = str(resp.get("output") or "")
        return ResidentResult(exit_code=int(resp["exit"]), output=output, err=resp.get("err"),
                              envelope=parse_envelope(output), elapsed_ms=elapsed_ms)

    def run(self, argv: Sequence[str], *, cwd: str | os.PathLike[str] | None = None, timeout: float = 60.0) -> ResidentResult:
        """Execute `argv` on the resident over Unix socket (auto-spawning on demand)."""
        if not self.ensure_running(timeout=min(timeout, 15.0)):
            raise RuntimeError(f"failed to start kimun resident for {self.root} using {self.kimun_bin}")
        t0 = time.perf_counter()
        resp = self._send_run(argv, cwd, timeout)
        return self._result_from(resp, (time.perf_counter() - t0) * 1000.0)
