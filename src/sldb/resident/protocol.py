"""Where a resident listens and what crosses its socket. Standard library only: the client
imports this before anything else.

A request is one `sendmsg`: `MAGIC`, a 4-byte length, a JSON header (`argv`, `prog`, `cwd`,
`env`) and, as ancillary data, the client's descriptors 0, 1 and 2. The resident answers one
status byte (`RUNNING` or `STALE`) and, once the command is done, `DONE`, a 4-byte length and
`{"code": <exit code>}`. The command writes straight to the client's descriptors, so nothing
of its output crosses the socket.
"""

from __future__ import annotations

import hashlib
import json
import os
import socket
import struct
import sys

MAGIC = b"SLDBR1"
RUNNING, STALE, DONE = b"R", b"S", b"D"

#: Environment that shapes what a process imports or how it encodes its streams, fixed for a
#: resident's life: a client whose values differ gets a resident of its own.
KEY_ENV = ("PYTHONPATH", "SLDB_SRC", "HOME", "LANG", "LC_ALL", "LC_CTYPE", "PYTHONIOENCODING", "PYTHONUTF8", "PYTHONHASHSEED", "PYTHONWARNINGS")

#: A Unix socket path is limited to 108 bytes on Linux; longer ones live in the runtime dir.
_MAX_SOCKET_PATH = 100


def resident_key(app: str, entry: str, code_dirs: list[str]) -> str:
    """Names one resident: the app, its entry point, the interpreter, the code it imports and
    the environment that decides how. Two clients with the same key may share a resident."""
    parts = [app, entry, sys.executable, sys.version, *code_dirs, *(f"{k}={os.environ.get(k, '')}" for k in KEY_ENV)]
    return hashlib.sha256("\0".join(parts).encode()).hexdigest()[:16]


def socket_path(root: str, key: str) -> str:
    """`<root>/.sldb_cache/resident/<key>.sock`, or one in the user's runtime dir when that path
    is too long for a Unix socket."""
    path = os.path.join(root, ".sldb_cache", "resident", f"{key}.sock")
    if len(path) <= _MAX_SOCKET_PATH:
        return path
    base = os.environ.get("XDG_RUNTIME_DIR") or f"/tmp/sldb-resident-{os.getuid()}"
    return os.path.join(base, f"{hashlib.sha256(path.encode()).hexdigest()[:24]}.sock")


def send_request(sock: socket.socket, header: dict, fds: list[int]) -> None:
    body = json.dumps(header).encode()
    socket.send_fds(sock, [MAGIC + struct.pack("!I", len(body)) + body], fds)


def recv_request(sock: socket.socket) -> tuple[dict, list[int]]:
    """The header and the descriptors of one request; ValueError on anything else."""
    data, fds, _flags, _addr = socket.recv_fds(sock, 65536, 3)
    head = len(MAGIC) + 4
    if not data.startswith(MAGIC) or len(data) < head:
        _reject(fds, "not a resident request")
    (size,) = struct.unpack("!I", data[len(MAGIC):head])
    body = data[head:] + recv_exact(sock, size - len(data[head:]))
    if len(body) < size:
        _reject(fds, "truncated resident request")
    return json.loads(body), fds


def _reject(fds: list[int], why: str) -> None:
    close_all(fds)
    raise ValueError(why)


def send(sock: socket.socket, data: bytes) -> bool:
    """False when the peer is gone."""
    try:
        sock.sendall(data)
        return True
    except OSError:
        return False


def done(code: int) -> bytes:
    body = json.dumps({"code": code}).encode()
    return DONE + struct.pack("!I", len(body)) + body


def recv_exact(sock: socket.socket, size: int) -> bytes:
    """`size` bytes, or fewer when the peer closed first."""
    data = b""
    while len(data) < size:
        chunk = sock.recv(size - len(data))
        if not chunk:
            break
        data += chunk
    return data


def recv_done(sock: socket.socket) -> int | None:
    """The exit code the resident sent; None when it closed without one."""
    head = recv_exact(sock, 5)
    if len(head) < 5 or head[:1] != DONE:
        return None
    (size,) = struct.unpack("!I", head[1:])
    body = recv_exact(sock, size)
    return int(json.loads(body)["code"]) if len(body) == size else None


def close_all(fds: list[int]) -> None:
    for fd in fds:
        try:
            os.close(fd)
        except OSError:
            pass
