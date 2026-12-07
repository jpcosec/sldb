"""A client that goes away mid-command (Ctrl-C, killed) interrupts the command, as Ctrl-C
would have interrupted it in process."""

from __future__ import annotations

import os
import select
import signal
import socket
import threading


class Abandon:
    """Watches the connection while a command runs; on the client's EOF it raises
    KeyboardInterrupt in the main thread. `stop()` ends the watch and says whether it fired."""

    def __init__(self, conn: socket.socket):
        self.conn, self.fired = conn, False
        self.wake_r, self.wake_w = os.pipe()
        self.thread = threading.Thread(target=self._watch, daemon=True)
        self.thread.start()

    def _watch(self) -> None:
        readable, _, _ = select.select([self.conn, self.wake_r], [], [])
        if self.wake_r in readable:
            return
        try:
            data = self.conn.recv(1, socket.MSG_PEEK)
        except OSError:
            data = b""
        if not data:
            self.fired = True
            signal.pthread_kill(threading.main_thread().ident, signal.SIGINT)

    def stop(self) -> bool:
        os.write(self.wake_w, b"x")
        self.thread.join()
        os.close(self.wake_r)
        os.close(self.wake_w)
        return self.fired
