from __future__ import annotations

import threading
from contextlib import contextmanager
from typing import Iterator


class PoolExhaustedError(Exception):
    pass


class ConnectionPool:
    def __init__(self, size: int) -> None:
        if size <= 0:
            raise ValueError("size must be positive")
        self._free = [f"conn-{i}" for i in range(size)]
        self._in_use: set[str] = set()
        self._slots = threading.BoundedSemaphore(size)  # counts free connections
        self._lock = threading.Lock()                   # protects _free / _in_use

    def acquire(self, timeout: float | None = None) -> str:
        if not self._slots.acquire(timeout=timeout):    # blocks while all are taken
            raise PoolExhaustedError()
        with self._lock:
            conn = self._free.pop()
            self._in_use.add(conn)
            return conn

    def release(self, conn: str) -> None:
        with self._lock:
            if conn not in self._in_use:
                raise ValueError(f"{conn} is not checked out")
            self._in_use.remove(conn)
            self._free.append(conn)
        self._slots.release()                           # wake one waiting acquire()

    @contextmanager
    def connection(self, timeout: float | None = None) -> Iterator[str]:
        conn = self.acquire(timeout)
        try:
            yield conn
        finally:
            self.release(conn)

    @property
    def available(self) -> int:
        with self._lock:
            return len(self._free)
