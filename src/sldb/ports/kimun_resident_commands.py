"""Los comandos de conveniencia sobre el residente de Kimun: eval, declare, pkg check y doctor."""

from __future__ import annotations

from typing import Any

from sldb.ports.resident_result import ResidentResult


def _eval_argv(code: str, memory: bool, read_only: bool) -> list[str]:
    """El argv de `eval` en el residente: memoria y solo-lectura si se piden, y el código tras `--`."""
    argv = ["eval"]
    if memory:
        argv.append("--memory")
    if read_only:
        argv.append("--read-only")
    argv.extend(["--", code])
    return argv


class KimunResidentCommands:
    """Comandos armados sobre el `run` del cliente (`KimunResidentClient`); comparte su estado."""

    def eval_expr(self, code: str, *, memory: bool = False, read_only: bool = False, timeout: float = 60.0) -> Any:
        """Evaluate an S-expression against the resident session and return `:value`."""
        res = self.run(_eval_argv(code, memory, read_only), timeout=timeout)
        if not res.ok:
            raise RuntimeError(f"kimun eval failed ({res.exit_code}): {res.output or res.err}")
        return res.data.get("value") if isinstance(res.data, dict) else res.data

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
