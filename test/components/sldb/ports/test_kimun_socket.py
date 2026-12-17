"""`send_request` reads both answers of a kimun resident: the output inside the JSON line, or a
head with `output-chars` (counted as the JVM does) and the output raw after it."""

from __future__ import annotations

import json
import socket
import threading
from pathlib import Path

import pytest

from sldb.ports.kimun_socket import send_request

OUTPUT = '{\n  "data" : "ñ 😀"\n}\n'
UNITS = len(OUTPUT.encode("utf-16-le")) // 2


def _ask(tmp_path: Path, *pieces: bytes):
    """What `send_request` returns when a resident answers `pieces`, one send each."""
    path = tmp_path / "s"
    with socket.socket(socket.AF_UNIX) as listener:
        listener.bind(str(path))
        listener.listen()

        def answer() -> None:
            conn, _ = listener.accept()
            with conn:
                conn.recv(65536)
                for piece in pieces:
                    conn.sendall(piece)

        server = threading.Thread(target=answer)
        server.start()
        try:
            return send_request(path, {"op": "run"}, timeout=5)
        finally:
            server.join()


def _head(units: int) -> bytes:
    return (json.dumps({"exit": 3, "output-chars": units}) + "\n").encode()


def test_the_output_after_the_head_is_read(tmp_path):
    assert _ask(tmp_path, _head(UNITS) + OUTPUT.encode()) == {"exit": 3, "output": OUTPUT}


def test_the_output_may_arrive_split_inside_a_character(tmp_path):
    raw = OUTPUT.encode()
    cut = raw.index("😀".encode()) + 2
    assert _ask(tmp_path, _head(UNITS), raw[:cut], raw[cut:])["output"] == OUTPUT


def test_the_output_inside_the_line_still_works(tmp_path):
    line = json.dumps({"exit": 0, "output": OUTPUT}) + "\n"
    assert _ask(tmp_path, line.encode()) == {"exit": 0, "output": OUTPUT}


def test_an_output_cut_short_is_an_error(tmp_path):
    with pytest.raises(RuntimeError, match="unread"):
        _ask(tmp_path, _head(UNITS), b"{")
