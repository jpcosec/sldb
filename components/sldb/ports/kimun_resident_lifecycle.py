"""El ciclo de vida del residente de Kimun: levantarlo si no está y pararlo cuando se pide."""

from __future__ import annotations

import subprocess
import time
from sldb.ports.kimun_socket import send_request


class KimunResidentLifecycle:
    """Levanta y para el residente del cliente (`KimunResidentClient`); comparte su estado."""

    def _start_command(self) -> list[str]:
        """El comando que levanta el residente desacoplado para este proyecto."""
        cmd = [self.kimun_bin, "resident", "start"]
        cmd += ["--root", self.root, "--socket", str(self.paths["socket"]), "--lock", str(self.paths["lock"])]
        cmd += ["--idle-ms", str(self.idle_ms)]
        return cmd

    def _spawn_resident(self) -> subprocess.Popen:
        """El proceso residente recién lanzado, con toda su salida a DEVNULL."""
        return subprocess.Popen(self._start_command(), cwd=self.root, env=self.env, stdin=subprocess.DEVNULL,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True, start_new_session=True)

    def _wait_for_ping(self, timeout: float, proc: subprocess.Popen) -> bool:
        """Si el residente responde antes de `timeout`, o el proceso lanzado terminó (otro pudo ganar el lock)."""
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if self.ping() is not None:
                return True
            if proc.poll() is not None:
                return self.ping() is not None
            time.sleep(0.025)
        return self.ping() is not None

    def ensure_running(self, *, timeout: float = 15.0) -> bool:
        """Ensure the per-project resident is running, spawning it detached if needed."""
        if self.ping() is not None:
            return True
        self.paths["dir"].mkdir(parents=True, exist_ok=True)
        return self._wait_for_ping(timeout, self._spawn_resident())

    def _wait_stopped(self, timeout: float, stopped: bool) -> bool:
        """Si el socket se cerró antes de `timeout`; el resultado de parar es el que ya se supo."""
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if self.ping(timeout=0.3) is None:
                return stopped
            time.sleep(0.02)
        return stopped

    def stop(self, *, timeout: float = 5.0) -> bool:
        """Stop the resident cleanly and wait briefly for its socket to close."""
        try:
            resp = send_request(self.socket_path, {"op": "stop"}, timeout=timeout)
            stopped = bool(resp and resp.get("stopped"))
        except OSError:
            return False
        return self._wait_stopped(timeout, stopped)
