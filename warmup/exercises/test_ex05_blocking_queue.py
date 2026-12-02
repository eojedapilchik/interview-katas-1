import threading
import time
from concurrent.futures import ThreadPoolExecutor

import pytest

from ex05_blocking_queue import BlockingQueue, QueueEmpty, QueueFull


def test_fifo():
    q = BlockingQueue(3)
    for i in range(3):
        q.put(i)
    assert [q.get() for _ in range(3)] == [0, 1, 2]
    assert len(q) == 0


def test_get_times_out_when_empty():
    with pytest.raises(QueueEmpty):
        BlockingQueue(1).get(timeout=0.05)


def test_put_times_out_when_full():
    q = BlockingQueue(1)
    q.put("a")
    with pytest.raises(QueueFull):
        q.put("b", timeout=0.05)


def test_get_blocks_until_put():
    q = BlockingQueue(1)
    got = []
    t = threading.Thread(target=lambda: got.append(q.get(timeout=2)))
    t.start()
    time.sleep(0.05)
    assert got == []
    q.put("hello")
    t.join(timeout=2)
    assert got == ["hello"]


def test_put_blocks_until_get():
    q = BlockingQueue(1)
    q.put("first")
    done = threading.Event()

    def producer():
        q.put("second", timeout=2)
        done.set()

    t = threading.Thread(target=producer)
    t.start()
    assert not done.wait(0.05)  # still blocked
    assert q.get() == "first"
    assert done.wait(2)
    assert q.get() == "second"
    t.join()


def test_many_producers_and_consumers_deliver_everything_once():
    q = BlockingQueue(5)
    n_producers, per_producer = 8, 200
    received = []
    lock = threading.Lock()

    def produce(p):
        for i in range(per_producer):
            q.put((p, i), timeout=5)

    def consume(_):
        for _ in range(per_producer):
            item = q.get(timeout=5)
            with lock:
                received.append(item)

    with ThreadPoolExecutor(max_workers=16) as pool:
        fs = [pool.submit(produce, p) for p in range(n_producers)]
        fs += [pool.submit(consume, c) for c in range(n_producers)]
        for f in fs:
            f.result(timeout=20)

    assert len(received) == n_producers * per_producer
    assert len(set(received)) == len(received)  # no duplicates
