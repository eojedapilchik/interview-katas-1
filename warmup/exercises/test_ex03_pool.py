import threading
import time
from concurrent.futures import ThreadPoolExecutor

import pytest

from ex03_pool import ConnectionPool, PoolExhaustedError


def test_acquire_and_release():
    pool = ConnectionPool(2)
    a = pool.acquire()
    b = pool.acquire()
    assert a != b and pool.available == 0
    pool.release(a)
    assert pool.available == 1


def test_times_out_when_exhausted():
    pool = ConnectionPool(1)
    pool.acquire()
    start = time.monotonic()
    with pytest.raises(PoolExhaustedError):
        pool.acquire(timeout=0.1)
    assert time.monotonic() - start >= 0.09


def test_release_unknown_or_twice_fails():
    pool = ConnectionPool(1)
    with pytest.raises(ValueError):
        pool.release("conn-0")  # never acquired
    c = pool.acquire()
    pool.release(c)
    with pytest.raises(ValueError):
        pool.release(c)
    assert pool.available == 1


def test_context_manager_releases_on_error():
    pool = ConnectionPool(1)
    with pytest.raises(RuntimeError):
        with pool.connection():
            raise RuntimeError("boom")
    assert pool.available == 1


def test_blocked_acquire_wakes_up_on_release():
    pool = ConnectionPool(1)
    held = pool.acquire()
    got = []

    t = threading.Thread(target=lambda: got.append(pool.acquire(timeout=2)))
    t.start()
    time.sleep(0.05)
    assert got == []  # still waiting
    pool.release(held)
    t.join(timeout=2)
    assert got == [held]


def test_never_more_than_size_in_use():
    pool = ConnectionPool(3)
    in_use = set()
    peak = 0
    lock = threading.Lock()

    def work(_):
        nonlocal peak
        with pool.connection(timeout=5) as conn:
            with lock:
                assert conn not in in_use  # never handed to two threads
                in_use.add(conn)
                peak = max(peak, len(in_use))
            time.sleep(0.005)
            with lock:
                in_use.discard(conn)

    with ThreadPoolExecutor(max_workers=12) as pool_exec:
        list(pool_exec.map(work, range(60), timeout=20))
    assert peak == 3
    assert pool.available == 3
